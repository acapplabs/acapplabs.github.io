# Turns a built English page into its Turkish twin.
# A page is cut into "segments": runs of text plus inline tags (em, strong, a, code...) between block tags.
# Each segment is looked up whole in tr_strings.TR, so a translation can reorder words around inline markup.
# Keys keep only tag names (<a>, <em>); the attributes are put back from the English page in order.
# Visible attributes (alt, aria-label, title, placeholder, meta description) and Rackside's data-words are looked up too.
# Elements marked translate="no" (and script, style, svg) are left alone.
import html, json, re

INLINE = {"em", "strong", "b", "i", "code", "br", "a", "span", "small", "sup", "abbr", "kbd", "u"}
SKIP = {"script", "style", "svg"}
ATTRS = ("alt", "aria-label", "title", "placeholder", "content")
TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*)>|<!--.*?-->", re.S)
OPEN = re.compile(r"<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>")
ATTR = re.compile(r'(\s)([a-zA-Z-]+)="([^"]*)"')
LETTERS = re.compile(r"[A-Za-z]{2}")
SAME = re.compile(r"^(Port|SFP) \d+$")   # port names read the same in Turkish


def key_of(s):
    """Whitespace folded, attributes dropped: '<a href="/x/">Read</a>' -> '<a>Read</a>'."""
    return OPEN.sub(lambda m: f"<{m.group(1)}>", " ".join(s.split()))


def restore(value, source):
    """Give each opening tag in a translation the attributes of the same tag in the English source, in order."""
    queues = {}
    for m in OPEN.finditer(source):
        queues.setdefault(m.group(1), []).append(m.group(0))
    return re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)>", lambda m: queues.get(m.group(1), [m.group(0)]).pop(0) if queues.get(m.group(1)) else m.group(0), value)


PIECE = re.compile(r"\s+|<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>|[^<\s]+|<")


def _unmatched(parts, a, b):
    """Indexes in parts[a:b] of tags that have no partner there (stack matching)."""
    stack, lone = [], set()
    for i in range(a, b):
        _, slash, name = parts[i]
        if name is None or name == "br":
            continue
        if not slash:
            stack.append(i)
        elif stack and parts[stack[-1]][2] == name:
            stack.pop()
        else:
            lone.add(i)
    return lone | set(stack)


def _trim(raw):
    """Move whitespace and tags without their partner (like a lone '</a> <a>') from the ends of a segment out of it."""
    parts = [(m.group(0), m.group(1), m.group(2)) for m in PIECE.finditer(raw)]
    a, b = 0, len(parts)
    while True:
        lone = _unmatched(parts, a, b)
        bad = lambda i: i in lone or (parts[i][2] is None and not parts[i][0].strip())
        a0, b0 = a, b
        while a < b and bad(a):
            a += 1
        while b > a and bad(b - 1):
            b -= 1
        if (a, b) == (a0, b0):
            break
    join = lambda seq: "".join(p[0] for p in seq)
    return join(parts[:a]), join(parts[a:b]), join(parts[b:])


def _is_segment(s):
    return bool(LETTERS.search(html.unescape(re.sub(r"<[^>]+>", "", s))))


def walk(src, on_segment, on_attr):
    """Rebuild src, passing every segment and every visible attribute value through the callbacks."""
    out, buf = [], []
    pos, skip_tag, depth = 0, None, 0

    def flush():
        if not buf:
            return
        raw = "".join(buf)
        buf.clear()
        head, core, tail = _trim(raw)
        out.append(head + (on_segment(core) if core and _is_segment(core) else core) + tail)

    for m in TAG.finditer(src):
        text, tag = src[pos:m.start()], m.group(0)
        pos = m.end()
        name, closing = (m.group(2) or "").lower(), m.group(1) == "/"
        if skip_tag:
            out.append(text + tag)
            if name == skip_tag and not tag.endswith("/>"):
                depth += -1 if closing else 1
                if depth == 0:
                    skip_tag = None
            continue
        if text:
            buf.append(text)
        if not closing and name and (name in SKIP or 'translate="no"' in tag):
            flush()
            out.append(_attrs(tag, on_attr))
            if not tag.endswith("/>"):
                skip_tag, depth = name, 1
            continue
        if name in INLINE:
            buf.append(_attrs(tag, on_attr) if not closing else tag)
            continue
        flush()
        out.append(_attrs(tag, on_attr) if name and not closing else tag)
    if skip_tag:
        out.append(src[pos:])
    else:
        buf.append(src[pos:])
        flush()
    return "".join(out)


def _attrs(tag, on_attr):
    def sub(m):
        k, v = m.group(2), m.group(3)
        if k == "data-words":
            return f'{m.group(1)}{k}="{on_attr(v, json_words=True)}"'
        if k in ATTRS and LETTERS.search(v) and not v.startswith(("http", "/", "#")):
            if k == "content" and 'name="description"' not in tag:
                return m.group(0)
            return f'{m.group(1)}{k}="{on_attr(v)}"'
        return m.group(0)
    return ATTR.sub(sub, tag)


def segments(src):
    """Every key a page needs, in order, for writing translations."""
    found = []
    def seg(s):
        found.append(key_of(s)); return s
    def att(v, json_words=False):
        if json_words:
            for pair in json.loads(html.unescape(v)).values():
                found.extend(key_of(p) for p in pair)
        else:
            found.append(key_of(html.unescape(v)))
        return v
    walk(src, seg, att)
    return [k for k in found if not SAME.match(k)]


def translate(src, table, missing):
    def look(raw):
        k = key_of(raw)
        if SAME.match(k):
            return raw
        if k in table:
            return restore(table[k], raw)
        missing.append(k)
        return raw
    def att(v, json_words=False):
        if json_words:
            words = json.loads(html.unescape(v))
            words = {k: [look(p) for p in pair] for k, pair in words.items()}
            return html.escape(json.dumps(words, ensure_ascii=False), quote=True)
        return html.escape(look(html.unescape(v)), quote=True)
    return walk(src, look, att)
