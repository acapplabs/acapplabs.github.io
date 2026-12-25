# Builds every page of the site: home, apps, studio pages, Wayfile, support, legal and licenses.
# Usage: python -I tools/build_pages.py <this repo> <app repo>/tasarim
# Legal texts come from the app repo (tasarim/*.md), the library list from its assets.
import pathlib, re, sys
sys.dont_write_bytecode = True
from urllib.parse import quote, unquote
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import i18n
from tr_strings import TR

ROOT = pathlib.Path(sys.argv[1])
TASARIM = pathlib.Path(sys.argv[2])
V = "22"  # bump when site.css or site.js change, so browsers drop cached copies

# Issue counts come straight from the app's test list, so the site never shows a stale number.
_issue_rows = [l for l in (TASARIM / "TEST_LISTESI.md").read_text(encoding="utf-8").split("## Bulunan hatalar", 1)[1].splitlines()
               if re.match(r"\| *\d+ *\|", l)]
ISSUES = len(_issue_rows)
RESOLVED = sum(not l.rstrip().rstrip("|").split("|")[-1].strip().startswith("Açık") for l in _issue_rows)
ISSUES_NOTE = f"{RESOLVED} already fixed or settled" if RESOLVED < ISSUES else "each fixed or explained"
ISSUES_NOTE_TR = f"{RESOLVED} tanesi çözüldü ya da netleşti" if RESOLVED < ISSUES else "hepsi çözüldü ya da açıklandı"
TR.update({
    f"<strong>{ISSUES}</strong><span>issues logged in testing, {ISSUES_NOTE}</span>": f"<strong>{ISSUES}</strong><span>sorun testte kayda geçti, {ISSUES_NOTE_TR}</span>",
    f"<strong>{ISSUES}</strong><span>issues logged, {ISSUES_NOTE}</span>": f"<strong>{ISSUES}</strong><span>sorun kayda geçti, {ISSUES_NOTE_TR}</span>",
})

HEAD = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#08104a">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/studio-logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={v}">
{alternates}
<script>
// Winter look from 1 December to 10 January, by the visitor's own date; ?winter=1 or ?winter=0 forces it for a preview.
(function () {{
  var c = document.documentElement.classList, d = new Date(), q = /[?&]winter=([01])/.exec(location.search);
  c.add("js");
  if (q ? q[1] === "1" : d.getMonth() === 11 || (d.getMonth() === 0 && d.getDate() <= 10)) c.add("winter");
}})();
</script>
</head>
<body>

<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="arr" viewBox="0 0 12 12"><path d="M3 9 9 3M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="left" viewBox="0 0 16 16"><path d="M10 3 5 8l5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
  <symbol id="right" viewBox="0 0 16 16"><path d="m6 3 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
</svg>

<header class="nav">
  <div class="wrap">
    <a class="brand" href="/"><img src="/assets/studio-logo.svg" alt="" width="34" height="34">AC App Labs</a>
    <ul class="menu" id="menu">
{nav}
    </ul>
    <a class="btn btn-blue" href="/contact/">Get in touch</a>
    {switch}
    <button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button>
  </div>
</header>
{subnav}
<section class="{hero_cls}">
  <canvas class="net" aria-hidden="true"></canvas>
  <div class="wrap">
{hero}
  </div>
</section>

<main{main_cls}>
{body}
</main>

<footer>
  <div class="wrap fgrid">
    <div>
      <a class="brand" href="/"><img src="/assets/studio-logo.svg" alt="" width="34" height="34">AC App Labs</a>
      <p>An independent software studio building clear, privacy-friendly apps for phones and computers.</p>
    </div>
{columns}
  </div>
  <div class="wrap fbottom">© <span id="y">2026</span> AC App Labs. All rights reserved.</div>
</footer>

<script src="/assets/site.js?v={v}"></script>
<!-- Visit counts: GoatCounter, no cookies and no personal data (see the Security page). -->
<script data-goatcounter="https://acapplabs.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""

HERE = ' aria-current="page"'
CHEV = '<svg class="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'


def nav(current):
    def item(href, label, extra=""):
        cur = HERE if current == href or (href != "/" and current.startswith(href)) else ""
        return f'      <li><a href="{href}"{cur}>{label}{extra}</a></li>'
    apps_cur = HERE if current.startswith(("/apps/", "/wayfile/", "/rackside/")) else ""
    return "\n".join([
        item("/", "Home"),
        f"""      <li>
        <button aria-expanded="false" aria-controls="mega"{apps_cur}>Apps {CHEV}</button>
        <div class="mega" id="mega">
          <a href="/wayfile/"><img src="/assets/wayfile.png" alt=""><span><b>Wayfile</b><small>File manager for Android</small></span><span class="tag">Soon</span></a>
          <a href="/rackside/"><img src="/assets/rackside-small.png" alt=""><span><b>Rackside</b><small>Network field kit for Windows</small></span><span class="tag">Soon</span></a>
          <a href="/apps/#game"><span class="slot" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="2" y="7" width="20" height="11" rx="5.5"/><path d="M7 10.5v4M5 12.5h4"/><circle cx="16" cy="11.5" r="1"/><circle cx="18" cy="13.8" r="1"/></svg></span><span><b>PC game</b><small>Coming soon on Steam</small></span><span class="tag">In design</span></a>
          <a href="/apps/#android"><span class="slot" aria-hidden="true">+</span><span><b>New Android app</b><small>Design and testing</small></span><span class="tag">In design</span></a>
          <a href="/apps/"><span class="slot" aria-hidden="true">≡</span><span><b>All apps</b><small>Everything we make</small></span><span></span></a>
        </div>
      </li>""",
        item("/about/", "Studio"),
        item("/process/", "How we work"),
        item("/security/", "Security"),
        item("/support/", "Support", ' <span class="badge-new">FAQ</span>'),
    ])


COLUMNS = [
    ("Apps", [("/wayfile/", "Wayfile"), ("/rackside/", "Rackside"), ("/apps/#game", "PC game"), ("/apps/#android", "New Android app"), ("/apps/", "All apps")]),
    ("Studio", [("/about/", "About the studio"), ("/process/", "How we work"), ("/security/", "Security"), ("/support/", "Support"), ("/contact/", "Contact")]),
    ("Legal", [("/wayfile/privacy/", "Privacy policy"), ("/wayfile/terms/", "Terms of use"), ("/wayfile/licenses/", "Licenses")]),
]


def footer(current):
    out = []
    for title, links in COLUMNS:
        items = "".join(f'<li><a href="{href}"{HERE if href == current else ""}>{label}</a></li>' for href, label in links)
        out.append(f"    <div><h4>{title}</h4><ul>{items}</ul></div>")
    return "\n".join(out)


WAYFILE_TABS = [("/wayfile/", "Overview"), ("/wayfile/privacy/", "Privacy policy"), ("/wayfile/terms/", "Terms of use"), ("/wayfile/licenses/", "Licenses"), ("/wayfile/help/", "Help")]


def subnav(current):
    if not current.startswith("/wayfile/"):
        return ""
    base = current.replace("/tr/", "/")
    links = "".join(f'<a href="{href}"{HERE if href == base else ""}>{label}</a>' for href, label in WAYFILE_TABS)
    return f'<nav class="subnav" aria-label="Wayfile"><div class="wrap"><span class="subnav-title"><img src="/assets/wayfile.png" alt="" width="24" height="24">Wayfile</span>{links}</div></nav>\n'


# ---------- Languages ----------
# English is the default at the root. Every page also gets a Turkish twin under /tr/, made by translating
# the built English page segment by segment (tools/i18n.py, strings in tools/tr_strings.py).
# Wayfile's privacy policy and terms are written in Turkish by hand and live at .../tr/ instead.
SITE = "https://acapplabs.com"
TR_PAGES = {"/", "/apps/", "/about/", "/process/", "/security/", "/wayfile/", "/rackside/", "/support/", "/contact/",
            "/wayfile/help/", "/wayfile/licenses/"}
HAND_TR = {"/wayfile/privacy/": "/wayfile/privacy/tr/", "/wayfile/terms/": "/wayfile/terms/tr/"}
MISSING = []


def tr_path(p):
    base, hash_, frag = p.partition("#")
    if base in HAND_TR:
        base = HAND_TR[base]
    elif base in TR_PAGES:
        base = "/tr" + base
    return base + hash_ + frag


def en_path(p):
    for en, tr in HAND_TR.items():
        if p == tr:
            return en
    return p[3:] if p.startswith("/tr/") else p


def switch(to, href):
    label, name = ("TR", "Türkçe") if to == "tr" else ("EN", "English")
    return f'<a class="lang-switch" href="{href}" hreflang="{to}" lang="{to}" translate="no" aria-label="{name}">{label}</a>'


def relink(src, missing):
    """Point a Turkish page's own links at Turkish pages, and translate mail subjects."""
    def sub(m):
        url = m.group(1)
        if url.startswith("mailto:") and "?subject=" in url:
            head, subj = url.split("?subject=", 1)
            key = unquote(subj)
            if key in TR:
                return f'href="{head}?subject={quote(TR[key])}"'
            missing.append(key)
            return m.group(0)
        if url.startswith("/") and not url.startswith(("/assets/", "/favicon")):
            return f'href="{tr_path(url)}"'
        return m.group(0)
    return re.sub(r'(?<!class="lang-switch" )href="([^"]*)"', sub, src)   # the switch keeps its English link


def page(path, title, desc, hero, body, lang="en", doc=True, hero_cls="page-hero"):
    en = en_path(path) if lang == "tr" else path
    tr = path if lang == "tr" else tr_path(path)
    alternates = (f'<link rel="alternate" hreflang="en" href="{SITE}{en}">\n<link rel="alternate" hreflang="tr" href="{SITE}{tr}">\n'
                  f'<link rel="alternate" hreflang="x-default" href="{SITE}{en}">') if tr != en else ""

    def render(language, sw):
        return HEAD.format(lang=language, title=title, desc=desc, hero=hero.rstrip(), body=body.strip("\n"), v=V, alternates=alternates,
                           switch=sw, main_cls=' class="doc"' if doc else "", columns=footer(en), nav=nav(en),
                           hero_cls=hero_cls, subnav=subnav(en))

    def write(p, html):
        out = ROOT / p.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8", newline="\n")
        print("wrote", out)

    if lang == "tr":
        # Written in Turkish already: only the menus and footer need translating.
        write(path, relink(i18n.translate(render("tr", switch("en", en)), TR, []), []))
        return
    write(path, render("en", switch("tr", tr) if tr != en else ""))
    if tr != en and path in TR_PAGES:
        miss = []
        write(tr, relink(i18n.translate(render("tr", switch("en", en)), TR, miss), miss))
        MISSING.extend((path, k) for k in miss)


ICONS = {
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
    "pc": '<rect x="2" y="4" width="15" height="11" rx="2"/><path d="M6 19h7M9.5 15v4"/><rect x="16" y="9" width="6" height="11" rx="1.5"/>',
    "nas": '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01"/>',
    "file": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M11 11h2M11 14h2M11 17h2"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.4-7 10-4-1.6-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "lang": '<path d="M3 5h18M3 12h18M3 19h12"/><circle cx="19" cy="19" r="2"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>',
    "flask": '<path d="M9 3h6M10 3v6L5 19a2 2 0 0 0 1.8 2.9h10.4A2 2 0 0 0 19 19l-5-10V3"/>',
    "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3M15 8l2 2"/>',
    "wifi": '<path d="M5 12.5a10 10 0 0 1 14 0M8 15.5a6 6 0 0 1 8 0"/><circle cx="12" cy="19" r="1"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>',
    "pen": '<path d="m4 20 4-1 11-11-3-3L5 16z"/><path d="m14 6 3 3"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M14 5l-4 14"/>',
    "rocket": '<path d="M5 15c-1 1-1.5 3.5-1.5 5.5 2 0 4.5-.5 5.5-1.5M9 15l-3-3c1-4 4.5-8.5 12-9-.5 7.5-5 11-9 12z"/><circle cx="15" cy="9" r="1.5"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "game": '<rect x="2" y="7" width="20" height="11" rx="5.5"/><path d="M7 10.5v4M5 12.5h4"/><circle cx="16" cy="11.5" r="1"/><circle cx="18" cy="13.8" r="1"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "term": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M12 15h5"/>',
    "pulse": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "rack": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M7 8h10M7 12h10M7 16h10"/><circle cx="8" cy="8" r=".6"/><circle cx="8" cy="12" r=".6"/><circle cx="8" cy="16" r=".6"/>',
}


def ico(name):
    return f'<span class="ico"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg></span>'


def cards(items, cls="cards"):
    rows = "\n".join(f'      <article class="card">{ico(i)}<h3>{t}</h3><p>{d}</p></article>' for i, t, d in items)
    return f'    <div class="{cls}">\n{rows}\n    </div>'


def more_cards(items):
    rows = []
    for i, t, short, points in items:
        lis = "".join(f"<li>{p}</li>" for p in points)
        rows.append(f'      <details class="more-card"><summary>{ico(i)}<span><b>{t}</b><small>{short}</small></span></summary>'
                    f'<div class="more-body"><ul>{lis}</ul></div></details>')
    return '    <div class="more-grid">\n' + "\n".join(rows) + "\n    </div>"


def head_center(kicker, title, sub=""):
    sub = f'<p style="max-width:40em;margin:0 auto;color:var(--muted)">{sub}</p>' if sub else ""
    return f'    <div class="head-center"><p class="kicker">{kicker}</p><h2>{title}</h2>{sub}</div>'


ARROW = '<svg class="arrow"><use href="#arr"/></svg>'
# Black cats peeking over the Contact us and Support buttons: eyes follow the pointer, they wave, tilt, duck and pop back up.
def peek_cat(kind):
    """kind "a" sits on Contact us (tail right, a paw that waves), "b" on Support (tail left, a puzzled tilt)."""
    tail = "M110 96c18 0 22-20 16-34-3-7 5-12 9-6" if kind == "a" else "M30 96c-18 0-22-20-16-34 3-7-5-12-9-6"
    q = '<text class="q" x="112" y="24">?</text>' if kind == "b" else ""
    # Winter only (hidden the rest of the year): a knitted hat perched between the ears, tilted its own way.
    hat = f"""<g class="hat winter-only" transform="rotate({-10 if kind == "a" else 9} 70 26) translate(70 26) scale(1.3) translate(-70 -26)">
              <path class="hat-dome" d="M56 25Q56 9 70 8.5Q84 9 84 25z"/><path class="hat-stripe" d="M58 19.5h24M59.5 14.5h21"/>
              <rect class="hat-cuff" x="53" y="22" width="34" height="8" rx="4"/>
              <path class="hat-rib" d="M58 24v4M62 24v4M66 24v4M70 24v4M74 24v4M78 24v4M82 24v4"/>
              <circle class="hat-pom" cx="70" cy="7.6" r="5.2"/>
            </g>"""
    # Wrapped high around the neck, over the chin: below the mouth, above the button's edge.
    scarf = """<g class="scarf winter-only"><path class="scarf-tail" d="M83 88l5 15 10-2-4-15z"/>
            <path class="scarf-band" d="M38 79Q70 92 102 79Q107 86 103 92Q70 105 37 92Q33 86 38 79z"/>
            <path class="scarf-stripe" d="M49 84.5v10M59 87v10M81 87v10M91 84.5v10M85 96l10-2"/></g>""" if kind == "b" else ""
    breath = '<g class="breath winter-only"><circle cx="84" cy="76" r="2.6"/><circle cx="92" cy="71" r="3.4"/><circle cx="101" cy="65" r="4.4"/></g>'
    return f"""<span class="peek peek-{kind}" aria-hidden="true"><svg viewBox="0 0 140 100" preserveAspectRatio="xMidYMax meet">
        <g class="kitty">
          <g class="tail"><path class="tail-rim" d="{tail}"/><path class="tail-fur" d="{tail}"/></g>
          <path class="fur" d="M28 102c0-24 18-36 42-36s42 12 42 36z"/>
          <g class="head">
            <g class="ear ear-l"><path class="fur" d="M37 50V15q1-5 5-2l21 17z"/><path class="ear-in" d="M42 39V22l13 10z"/></g>
            <g class="ear ear-r"><path class="fur" d="M103 50V15q-1-5-5-2L77 30z"/><path class="ear-in" d="M98 39V22L85 32z"/></g>
            <ellipse class="fur" cx="70" cy="57" rx="40" ry="33"/>
            <g class="eyes">
              <circle class="white" cx="54" cy="56" r="12.5"/><circle class="white" cx="86" cy="56" r="12.5"/>
              <g class="pup"><circle class="pupil" cx="54" cy="57" r="8"/><circle class="shine" cx="57.5" cy="53" r="3.3"/><circle class="shine" cx="51" cy="60.5" r="1.4"/></g>
              <g class="pup"><circle class="pupil" cx="86" cy="57" r="8"/><circle class="shine" cx="89.5" cy="53" r="3.3"/><circle class="shine" cx="83" cy="60.5" r="1.4"/></g>
            </g>
            <path class="lid" d="M42 57q12 7 24 0M74 57q12 7 24 0"/>
            <path class="nose" d="M67.4 70h5.2l-2.6 3.2z"/>
            <path class="mouth" d="M70 73.2q-2.6 3.2-5.4 1.6M70 73.2q2.6 3.2 5.4 1.6"/>
            <path class="whisk" d="M36 66l-17-3M36 71l-17 1M104 66l17-3M104 71l17 1"/>
            {breath}
            {hat}
          </g>
          {scarf}
          <ellipse class="fur paw-l" cx="52" cy="100" rx="12" ry="7"/>
          <g class="paw"><ellipse class="fur" cx="88" cy="100" rx="12" ry="7"/></g>
        </g>{q}
      </svg></span>"""

# ---------- Home ----------
page("/", "AC App Labs – Independent software studio",
     "AC App Labs is an independent software studio making Android apps, Windows tools and PC games. Privacy first, tested hard, built with care.",
     f"""    <ul class="now" aria-label="What we are working on"><li class="holiday">Happy holidays from the studio</li><li>Wayfile, soon on Google Play</li><li>Rackside, in field testing</li><li class="design">A PC game and a new Android app, in design</li></ul>
    <h1><span class="ln"><span>Made with care,</span></span><span class="ln"><span>kept simple.</span></span></h1>
    <p class="lead">AC App Labs is a small, independent software studio. We make Android apps, Windows tools and PC games, and we design, build, translate and test every one of them ourselves.</p>
    <div class="actions">
      <a class="btn btn-blue" href="/apps/">Explore our apps</a>
      <a class="btn btn-ghost" href="/contact/">Get in touch</a>
    </div>""",
     f"""
<section class="manifest">
  <div class="wrap">
    <p>We are a small studio that builds the whole thing. From the first sketch to the last update, nobody else decides what goes into our software, so we keep it <em>simple,</em> <em>private</em> and <em>well tested.</em> We would rather ship one thing that works than five that almost do.</p>
    <a class="more-link" href="/about/">More about the studio {ARROW}</a>
  </div>
</section>

<section class="block" id="apps" style="padding-top:60px">
  <div class="wrap">
    <div class="head-row up"><h2>Our apps and games</h2><a class="more-link" href="/apps/">All apps {ARROW}</a></div>
    <div class="app-stack">
      <a class="app-panel" href="/wayfile/" style="--glow:#6b3be0">
        <div class="txt">
          <span class="kind"><img src="/assets/wayfile.png" alt="" width="42" height="42">Android, coming soon to Google Play</span>
          <h3>Wayfile</h3>
          <p>A tidy, private file manager. Browse and clean up your phone, and move files to your computer or NAS over Wi-Fi.</p>
          <ul class="ticks"><li>Browse, search and organize every file</li><li>Free up space with a clear cleanup</li><li>Send files to your computer with a one-time PIN</li><li>14 languages, Android 8 and up</li></ul>
          <span class="btn btn-blue">Explore Wayfile {ARROW}</span>
        </div>
        <div class="vis" aria-hidden="true"><img class="v-pc" src="/assets/wayfile-pc.jpg" alt="" width="960" height="600"><img class="v-ph" src="/assets/wayfile-home.jpg" alt="" width="540" height="1200"></div>
      </a>
      <a class="app-panel" href="/rackside/" style="--glow:#10a37f">
        <div class="txt">
          <span class="kind"><img src="/assets/rackside.png" alt="" width="42" height="42">Windows 10 and 11, in field testing</span>
          <h3>Rackside</h3>
          <p>The all-in-one network field kit for anyone standing at a rack cabinet with a laptop.</p>
          <ul class="ticks"><li>Switch handbook for 11 brands</li><li>SSH, Telnet and console-cable terminal</li><li>Live front panel and port errors over SNMP</li><li>No install, no account, works offline</li></ul>
          <span class="btn btn-blue">Explore Rackside {ARROW}</span>
        </div>
        <div class="vis" aria-hidden="true"><img class="v-wide" src="/assets/rackside-panel.jpg" alt="" width="1320" height="860"><img class="v-small" src="/assets/rackside-lights.jpg" alt="" width="420" height="324"></div>
      </a>
    </div>
    <div class="soon-row">
      <a class="soon" href="/apps/#game"><span class="status-chip">PC game, in design</span><svg viewBox="0 0 240 240" aria-hidden="true"><circle cx="120" cy="120" r="50"/><circle cx="120" cy="120" r="80"/><circle cx="120" cy="120" r="110"/><circle class="sweep" cx="120" cy="120" r="80"/></svg><h3>Our first game</h3><p>We are making a game for PC. It is in design and testing now, and it will come to Steam.</p></a>
      <a class="soon" href="/apps/#android"><span class="status-chip">Android, in design</span><svg viewBox="0 0 240 240" aria-hidden="true"><circle cx="120" cy="120" r="50"/><circle cx="120" cy="120" r="80"/><circle cx="120" cy="120" r="110"/><circle class="sweep" cx="120" cy="120" r="110" style="animation-duration:9s"/></svg><h3>A new Android app</h3><p>Our next app for Android is being designed and tested. We will share its name when it is ready.</p></a>
    </div>
  </div>
</section>

<section class="cta" id="contact">
  <div class="marquee" aria-hidden="true"><span>Design Build Translate Test Ship</span><span>Design Build Translate Test Ship</span></div>
  <div class="wrap up">
    <h2>Let's talk</h2>
    <p>Questions, ideas, feedback or business. We read every message.</p>
    <div class="actions cat-actions">
      <a class="btn btn-blue has-cat" href="/contact/">{peek_cat("a")}Contact us {ARROW}</a>
      <a class="btn btn-ghost has-cat" href="/support/">{peek_cat("b")}Support</a>
    </div>
  </div>
</section>
""", doc=False, hero_cls="hero home")

TESTS_LOG = """<section class="block soft">
  <div class="wrap log-split">
    <div class="up"><h2>We try to break it before you can</h2><p class="lede">What Wayfile went through before release.</p><a class="btn btn-line" href="/security/">Our security approach</a></div>
    <ul class="log">
      <li><span class="ok">Refused</span><div><b>Attacked on purpose</b><span>About 30 attack attempts from the same Wi-Fi: wrong PINs, other computers, forged requests. All refused.</span></div></li>
      <li><span class="ok">No crash</span><div><b>Booby-trapped files</b><span>ZIP files that lie about their size or try to escape their folder, and a 20,000 × 20,000 pixel image. Nothing written outside.</span></div></li>
      <li><span class="ok">Shown</span><div><b>Tricky file names</b><span>Names with hidden direction characters that disguise an app as a document are shown as they really are.</span></div></li>
      <li><span class="ok">Passed</span><div><b>Real-world networks</b><span>Open Wi-Fi without a password, mobile data, and a phone locked in the middle of a transfer.</span></div></li>
      <li><span class="ok">Passed</span><div><b>Many phones, many versions</b><span>Real phones of different brands and many Android versions, checked against a 79-step test list.</span></div></li>
      <li><span class="ok">~0.3 s</span><div><b>Speed, measured</b><span>Cold start timed on a real phone: about a third of a second.</span></div></li>
    </ul>
  </div>
</section>"""

# ---------- Apps ----------
page("/apps/", "Apps – AC App Labs",
     "Apps by AC App Labs: Wayfile, a private file manager for Android, Rackside, a network field kit for Windows, and what comes next.",
     """    <p class="eyebrow">AC App Labs</p>
    <h1>Our <span>apps</span></h1>
    <p class="lead">One app on its way to Google Play, a network tool for Windows in field testing, a game for Steam and a new Android app in the works.</p>""",
     f"""
<section class="block">
  <div class="wrap">
    <div class="split">
      <div class="collage">
        <div class="pc"><img src="/assets/wayfile-pc.jpg" alt="" width="960" height="600"></div>
        <div class="ph"><img src="/assets/wayfile-home.jpg" alt="" width="540" height="1200"></div>
      </div>
      <div>
        <p class="kicker">Android · Coming soon to Google Play</p>
        <h2>Wayfile</h2>
        <p class="lead">A tidy, private file manager for Android, with Wi-Fi transfer to your computer and NAS.</p>
        <ul class="ticks">
          <li>Browse, search and organize every file</li>
          <li>Free up space with a clear cleanup</li>
          <li>Send files to your computer or NAS over Wi-Fi</li>
          <li>14 languages, Android 8 and up</li>
        </ul>
        <a class="btn btn-blue" href="/wayfile/">Explore Wayfile {ARROW}</a>
      </div>
    </div>
  </div>
</section>

<section class="block soft" id="rackside">
  <div class="wrap split">
    <div>
      <p class="kicker">Windows · Field testing</p>
      <h2>Rackside</h2>
      <p class="lead">The all-in-one network field kit for anyone standing at a rack cabinet with a laptop.</p>
      <ul class="ticks">
        <li>Switch handbook for 11 brands: factory IP, login, lights and commands</li>
        <li>Built-in SSH, Telnet and console-cable terminal</li>
        <li>Live front panel, port errors and fiber light over SNMP</li>
        <li>No install, no account, works without internet</li>
      </ul>
      <a class="btn btn-blue" href="/rackside/">Explore Rackside {ARROW}</a>
    </div>
    <div class="shot-card"><img src="/assets/rackside-panel.jpg" alt="Rackside reading a switch's front panel" width="1320" height="860"></div>
  </div>
</section>

<section class="block" id="game">
  <div class="wrap intro">
    <div><span class="status-chip">Coming soon on Steam</span><p class="kicker" style="margin-top:18px">PC game · Design and testing</p><h2>Our first game</h2></div>
    <div>
      <p class="big">We are making a game for PC. It is in the design and testing stage, and it will be released on Steam.</p>
      <p>We are building it with the same care as our apps, tested on real machines before release. Its name, screenshots and Steam page will appear here when they are ready.</p>
    </div>
  </div>
</section>

<section class="block soft" id="android">
  <div class="wrap intro">
    <div><span class="status-chip">In design</span><p class="kicker" style="margin-top:18px">Android · Design and testing</p><h2>A new Android app</h2></div>
    <div>
      <p class="big">Our next Android app is being designed and tested.</p>
      <p>Like Wayfile, it will be private by default, translated with care and tested on real phones before it reaches Google Play. We will share its name and details when it is ready.</p>
    </div>
  </div>
</section>
""", doc=False)

# ---------- Studio ----------
page("/about/", "About the studio – AC App Labs",
     "AC App Labs is a small, independent software studio. Our goals, values and journey so far.",
     """    <p class="eyebrow">The studio</p>
    <h1>Small studio, <span>full ownership</span></h1>
    <p class="lead">Design, code, testing and translation all happen here, for every app we make.</p>""",
     f"""
<section class="block">
  <div class="wrap intro">
    <div><p class="kicker">Who we are</p><h2>An independent software studio</h2></div>
    <div>
      <p class="big">AC App Labs builds apps for phones and computers that are clear to use and respectful of your data.</p>
      <p>We are small on purpose. Nobody else decides what goes into our apps, so we can keep them simple, private and well tested. Wayfile, our first app, started as the file manager we wanted on our own phones.</p>
    </div>
  </div>
</section>

<section class="block soft">
  <div class="wrap">
{head_center("Our goals", "What we aim for")}
{cards([("heart", "Software people trust", "Apps that do what they say, keep your data on your device and never surprise you."),
        ("lang", "Clear for everyone", "Plain words and readable screens in many languages, for experts and first-time users alike."),
        ("clock", "Built to last", "Careful releases, a public changelog and fixes before new features."),
        ("shield", "Privacy by default", "No account where none is needed, and nothing leaves the device unless you send it."),
        ("game", "Apps and games", "From useful tools for your phone to games for your PC."),
        ("users", "Listening to users", "Your questions and feedback shape what we build next.")])}
  </div>
</section>

<section class="block">
  <div class="wrap">
{head_center("Our journey", "How it started")}
    <ol class="timeline">
      <li><span class="dot">01</span><span class="when">October 2026</span><h3>Wayfile begins</h3><p>A file manager in the style of a desktop explorer: two panes, copy and move with Undo, recycle bin and tags.</p></li>
      <li><span class="dot">02</span><span class="when">October 2026</span><h3>Phone meets computer</h3><p>Transfer to a computer's browser with a one-time PIN, and to NAS and shared folders over the local network.</p></li>
      <li><span class="dot">03</span><span class="when">October 2026</span><h3>14 languages and this website</h3><p>Every screen translated, including right-to-left Arabic; acapplabs.com goes live.</p></li>
      <li><span class="dot">04</span><span class="when">Now</span><h3>Testing and security review</h3><p>Real-device tests and three rounds of security review before the Google Play release.</p></li>
      <li><span class="dot">05</span><span class="when">Next</span><h3>Google Play, Steam and more</h3><p>Wayfile's release on Google Play, our first PC game coming to Steam, and a new Android app now in design and testing.</p></li>
    </ol>
  </div>
</section>
""", doc=False)

# ---------- Process ----------
STEPS = [
    ("Plan", "Every app starts with a written plan: what it must do well, step by step, with each decision recorded and the reason next to it."),
    ("Design", "We sketch the screens and write the words before the code. If a screen needs a manual, it is redesigned."),
    ("Build", "Native code for each platform. Release builds are small and signed, and every change is kept in version control."),
    ("Translate", "Every text exists in all 14 languages before release, checked by a script so none is missing, with right-to-left layout for Arabic."),
    ("Test on real devices", "Each feature is tried on real phones of different brands and on Android versions from 9 to 17, from a written test list."),
    ("Security review", "We read the code looking for weaknesses, then try to break the app from an attacker's side, on the same Wi-Fi and with crafted files."),
    ("Release and support", "Updates go out through Google Play with a public changelog. Security fixes come first, and important ones must be installed when the app opens."),
]
page("/process/", "How we work – AC App Labs",
     "How AC App Labs builds apps: planning, design, native development, translation, real-device testing, security review and release.",
     """    <p class="eyebrow">How we work</p>
    <h1>Our <span>development process</span></h1>
    <p class="lead">Seven steps every app goes through, from the first idea to updates after release.</p>""",
     f"""
<section class="block">
  <div class="wrap">
    <ol class="timeline">
{chr(10).join(f'      <li><span class="dot">{n:02d}</span><h3>{t}</h3><p>{d}</p></li>' for n, (t, d) in enumerate(STEPS, 1))}
    </ol>
  </div>
</section>

{TESTS_LOG}

<section class="block">
  <div class="wrap">
{head_center("In numbers", "Wayfile's road to release")}
    <div class="stats">
      <div><strong>79</strong><span>steps in the written test list</span></div>
      <div><strong>9–17</strong><span>Android versions checked</span></div>
      <div><strong>{ISSUES}</strong><span>issues logged in testing, {ISSUES_NOTE}</span></div>
      <div><strong>3</strong><span>security review rounds</span></div>
    </div>
  </div>
</section>
""", doc=False)

# ---------- Security ----------
page("/security/", "Security – AC App Labs",
     "How AC App Labs protects your data: no account or server, protected local transfers, encrypted passwords and regular attacker-view testing.",
     """    <p class="eyebrow">Security</p>
    <h1>Privacy is <span>where we start</span></h1>
    <p class="lead">What we do to keep your files and data safe, in plain words. Tap a card to read the details.</p>""",
     f"""
<section class="block">
  <div class="wrap">
{more_cards([
    ("shield", "No account, no server of ours", "Your files stay on your phone.",
     ["Wayfile works without sign-up or login.", "We do not run a server that receives your files.", "Files leave the phone only when you send them: to your computer, your network storage or an app you choose."]),
    ("lock", "Protected computer transfers", "Your computer has to prove it is allowed in.",
     ["A six-digit PIN that works once.", "Every connection is approved on the phone.", "The session is tied to that computer and ends when the phone locks.", "Too many wrong PINs stop the server.", "Connections over mobile data are refused."]),
    ("wifi", "Careful on open networks", "A warning before you use an open Wi-Fi.",
     ["On Wi-Fi without a password, Wayfile warns before starting a transfer and keeps a warning on screen while it runs (Android 12 and later).", "Outgoing internet traffic is always encrypted (HTTPS)."]),
    ("users", "Safe on shared computers", "Internet cafés, schools and libraries.",
     ["Mark the computer as shared when signing in: the session ends after 2 idle minutes and as soon as the tab closes.", "The page signs out and clears itself after a while without activity.", "After disconnecting, it reminds you to delete downloaded files."]),
    ("key", "Encrypted passwords", "Network passwords can't be read off the phone.",
     ["Saved NAS and PC passwords are encrypted with Android's hardware-backed key store and can't be decrypted on another device.", "They are left out of backups and device transfers.", "Editing a network location never shows the saved password."]),
    ("file", "Safe with untrusted files", "Archives and file names can't trick the app.",
     ["ZIP entries that try to write outside the target folder are skipped, and free space is checked first.", "File names with hidden direction characters can't pass an app off as a document.", "Other apps can't make Wayfile open or copy its private data."]),
    ("eye", "Tested like an attacker", "Three rounds of review before launch.",
     ["A code review for weaknesses, a deep review of every file operation, and a hands-on attempt to break the app from the same Wi-Fi.", "Every finding is fixed and re-tested before release."]),
    ("bolt", "Fast security updates", "Fixes reach you quickly.",
     ["Security fixes are released through Google Play.", "Important updates are offered as soon as you open the app and must be installed to continue.", "Every change is listed in a public changelog."]),
])}
  </div>
</section>

<section class="block soft" id="report">
  <div class="wrap intro">
    <div><p class="kicker">Found a problem?</p><h2>Report a security issue</h2></div>
    <div>
      <p class="big">If you think you have found a security problem in one of our apps, please tell us privately first.</p>
      <p>Write to <a class="more-link" href="mailto:info@acapplabs.com?subject=Security%20report">info@acapplabs.com</a> with "Security report" in the subject, what you found and how to reproduce it. Please give us time to fix it before sharing it publicly. The full details of what Wayfile does with data are in the <a class="more-link" href="/wayfile/privacy/">privacy policy</a>.</p>
      <p>This website counts visits with <a class="more-link" href="https://www.goatcounter.com">GoatCounter</a>: no cookies, no personal data, nothing that follows you to other sites. We only see totals, such as how many people opened a page and which country or website they came from.</p>
    </div>
  </div>
</section>
""", doc=False)

# ---------- Wayfile ----------
SHOWCASE = """<div class="showcase-band"><div class="wrap showcase" id="closer">
  <div class="stage">
    <div class="stage-head">
      <div class="stage-title"><img src="/assets/wayfile.png" alt="" width="44" height="44"><div><b>A closer look at Wayfile</b><small>Tap a number to see what it does</small></div></div>
      <div class="seg" role="tablist">
        <button role="tab" aria-selected="true" data-view="v-phone">Phone</button>
        <button role="tab" aria-selected="false" data-view="v-pc">Computer</button>
      </div>
    </div>
    <div class="view phone" id="v-phone">
      <ol class="notes left">
        <li><button data-i="1"><span class="n">01</span><span><b>Ready for your PC</b><span class="t">Send files over Wi-Fi. No cable, no account.</span></span></button></li>
        <li><button data-i="2"><span class="n">02</span><span><b>Added today</b><span class="t">Downloads, saves and shares from today in one place.</span></span></button></li>
      </ol>
      <div class="screen">
        <img src="/assets/wayfile-home.jpg" alt="Wayfile home screen" width="540" height="1200">
        <button class="hot" data-i="1" style="left:57%;top:6.3%" aria-label="1">1</button>
        <button class="hot" data-i="2" style="left:4%;top:21%" aria-label="2">2</button>
        <button class="hot" data-i="3" style="left:27%;top:52%" aria-label="3">3</button>
        <button class="hot" data-i="4" style="left:5%;top:72.5%" aria-label="4">4</button>
      </div>
      <ol class="notes left">
        <li><button data-i="3"><span class="n">03</span><span><b>Storage at a glance</b><span class="t">Real sizes, read from the disk itself.</span></span></button></li>
        <li><button data-i="4"><span class="n">04</span><span><b>Every file by type</b><span class="t">Images, videos, documents, archives and apps.</span></span></button></li>
      </ol>
      <ol class="notes all">
        <li><button data-i="1"><span class="n">01</span><span><b>Ready for your PC</b><span class="t">Send files over Wi-Fi. No cable, no account.</span></span></button></li>
        <li><button data-i="2"><span class="n">02</span><span><b>Added today</b><span class="t">Downloads, saves and shares from today in one place.</span></span></button></li>
        <li><button data-i="3"><span class="n">03</span><span><b>Storage at a glance</b><span class="t">Real sizes, read from the disk itself.</span></span></button></li>
        <li><button data-i="4"><span class="n">04</span><span><b>Every file by type</b><span class="t">Images, videos, documents, archives and apps.</span></span></button></li>
      </ol>
    </div>
    <div class="view wide" id="v-pc" hidden>
      <div class="screen">
        <img src="/assets/wayfile-pc.jpg" alt="Wayfile transfer page in a computer's browser" width="960" height="600">
        <button class="hot" data-i="1" style="left:61%;top:13%" aria-label="1">1</button>
        <button class="hot" data-i="2" style="left:33%;top:46%" aria-label="2">2</button>
        <button class="hot" data-i="3" style="left:33%;top:57%" aria-label="3">3</button>
        <button class="hot" data-i="4" style="left:33%;top:73%" aria-label="4">4</button>
      </div>
      <ol class="notes">
        <li><button data-i="1"><span class="n">01</span><span><b>Your language</b><span class="t">The page follows the browser's language.</span></span></button></li>
        <li><button data-i="2"><span class="n">02</span><span><b>One-time PIN</b><span class="t">Six digits from the phone, valid once.</span></span></button></li>
        <li><button data-i="3"><span class="n">03</span><span><b>Approved on the phone</b><span class="t">Every connection is confirmed there.</span></span></button></li>
        <li><button data-i="4"><span class="n">04</span><span><b>Direct, no server</b><span class="t">Same network only; files never go to a server.</span></span></button></li>
      </ol>
    </div>
  </div>
</div></div>"""

page("/wayfile/", "Wayfile – File manager for Android",
     "Wayfile is a file manager for Android: browse and organize files, free up space, and send files to your computer or NAS over Wi-Fi. Your files stay on your device.",
     f"""    <img class="app-icon" src="/assets/wayfile.png" alt="" width="88" height="88">
    <h1>Wayfile</h1>
    <p class="lead">A tidy, private file manager for Android, with Wi-Fi transfer to your computer and NAS.</p>
    <span class="status">Coming soon to Google Play</span>""",
     f"""
{SHOWCASE}

<section class="block" id="features">
  <div class="wrap">
{head_center("What it does", "Everything your files need, in one clear app", "Tap a card to see the details.")}
{more_cards([
    ("folder", "Browse and organize", "Every file and folder, the way a computer shows them.",
     ["Two panes side by side for copying and moving.", "Undo after copy, move, rename and delete.", "Tags, a file basket for collecting files, and a recycle bin you can restore from.", "Go straight to any folder by typing its address."]),
    ("search", "Find anything", "Search names, and the text inside documents.",
     ["Search the text of PDF, Word and Excel files, right on the phone.", "Categories for images, videos, audio, documents, archives and apps.", "\"Added today\" lists everything that arrived today."]),
    ("trash", "Free up space", "See what fills your phone and clear it.",
     ["Large files, duplicates and app caches.", "The camera copy is kept as the original when duplicates look alike.", "Shrink photos and videos before sharing them."]),
    ("pc", "Computer over Wi-Fi", "Send files both ways from any browser.",
     ["Nothing to install on the computer.", "A one-time PIN and approval on the phone.", "Download a whole folder as one ZIP; live progress with speed and time left."]),
    ("nas", "NAS and shared folders", "Work with your network storage.",
     ["Browse, upload and download on SMB network locations.", "Back up your phone's photos, documents and messaging media.", "Keep a folder in sync with one-way sync; transfers resume after a dropped connection."]),
    ("box", "Archives and contact cards", "ZIP files and .vcf cards open inside the app.",
     ["Open, extract and create ZIP files, including old Windows ZIPs with Turkish names.", "See the people in a .vcf file and add one or several to your contacts."]),
])}
  </div>
</section>

<section class="block soft" id="tested">
  <div class="wrap">
{head_center("How it is tested", "Tried on real phones before you get it")}
    <div class="stats">
      <div><strong>79</strong><span>steps in the written test list</span></div>
      <div><strong>{ISSUES}</strong><span>issues logged, {ISSUES_NOTE}</span></div>
      <div><strong>9–17</strong><span>Android versions checked</span></div>
      <div><strong>3</strong><span>security review rounds</span></div>
    </div>
    <div class="cards mt">
      <article class="card">{ico("flask")}<h3>Every feature, step by step</h3><p>Install, start-up time, file operations, cleanup, PC and NAS transfer, languages and permissions, each with an expected result.</p></article>
      <article class="card">{ico("eye")}<h3>Attacks tried on purpose</h3><p>Wrong PINs, requests from another computer, crafted ZIP files and misleading file names are all refused.</p></article>
      <article class="card">{ico("bolt")}<h3>Real-world conditions</h3><p>Locked screens mid-transfer, open networks, battery savers and very large files.</p></article>
    </div>
  </div>
</section>

<section class="block" id="tips">
  <div class="wrap">
{head_center("Usage tips", "Get more out of Wayfile", "Small things that make a big difference.")}
{more_cards([
    ("eye", "Not sure what a tile does?", "Every home screen tile has an ⓘ button.",
     ["Tap ⓘ to read what the tile is for and how to use it, with a shortcut to open it."]),
    ("pc", "Send files to your computer", "Same Wi-Fi, a browser and a PIN.",
     ["Open PC transfer in Wayfile.", "Type the address it shows into the computer's browser.", "Enter the PIN and approve on the phone."]),
    ("users", "On a shared computer?", "Tick \"This is a shared computer\" when signing in.",
     ["The session ends after 2 idle minutes and when the tab closes.", "Delete what you downloaded before you leave."]),
    ("clock", "Changed your mind?", "Undo is right there.",
     ["After copying, moving, renaming or deleting, tap Undo in the address bar.", "Deleted items go to the recycle bin first, so you can restore them."]),
    ("bolt", "Transfers stop in the background?", "Some phones pause apps to save battery.",
     ["Settings has a battery guide with the exact steps for Xiaomi, Samsung, Huawei, OPPO, vivo and others."]),
    ("nas", "NAS only at home", "Keep network locations to Wi-Fi.",
     ["Each network location can be set to connect only over Wi-Fi, so it never uses mobile data."]),
])}
  </div>
</section>

<section class="block soft">
  <div class="wrap split">
    <div class="collage">
      <div class="pc"><img src="/assets/wayfile-pc.jpg" alt="Wayfile's transfer page in a computer's browser" width="960" height="600"></div>
      <div class="ph"><img src="/assets/wayfile-home.jpg" alt="Wayfile home screen on a phone" width="540" height="1200"></div>
    </div>
    <div>
      <p class="kicker">Private by design</p>
      <h2>Your files stay on your phone</h2>
      <ul class="ticks">
        <li>No account or sign-up.</li>
        <li>Transfers go straight to your own computer or NAS on your local network.</li>
        <li>Every computer connection is approved on the phone, with a PIN that works once.</li>
        <li>Wayfile never reads your contacts; it only hands a contact card to your phone's Contacts app when you ask.</li>
      </ul>
      <div class="actions" style="display:flex;flex-wrap:wrap;gap:12px">
        <a class="btn btn-blue" href="/wayfile/privacy/">Privacy policy {ARROW}</a>
        <a class="btn btn-line" href="/security/">Security</a>
      </div>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap">
{head_center("Details", "Good to know")}
    <div class="facts-row">
      <div><strong>Android 8.0 or newer</strong><span>Phones and tablets.</span></div>
      <div><strong>14 languages</strong><span>Including right-to-left Arabic.</span></div>
      <div><strong>Free with small ads</strong><span>A one-time Pro purchase removes them.</span></div>
    </div>
    <div class="doc-links" style="justify-content:center">
    </div>
  </div>
</section>

<section class="block soft" id="legal">
  <div class="wrap">
{head_center("Privacy and terms", "The rules, in plain words", "Wayfile's privacy policy and terms of use, in English and Turkish.")}
    <div class="cards">
      <a class="card link-card" href="/wayfile/privacy/">{ico("shield")}<h3>Privacy policy</h3><p>What Wayfile does with data: files stay on your phone, what ads collect, permissions and why.</p><span class="more-link">Read {ARROW}</span></a>
      <a class="card link-card" href="/wayfile/terms/">{ico("file")}<h3>Terms of use</h3><p>The agreement for using Wayfile: your responsibilities, Pro, liability and how to reach us.</p><span class="more-link">Read {ARROW}</span></a>
      <a class="card link-card" href="/wayfile/licenses/">{ico("box")}<h3>Open-source licenses</h3><p>The libraries Wayfile is built with, and their licenses.</p><span class="more-link">Read {ARROW}</span></a>
    </div>
    <div class="doc-links" style="justify-content:center">
      <a class="btn btn-line" href="/wayfile/privacy/tr/">Gizlilik politikası (Türkçe)</a>
      <a class="btn btn-line" href="/wayfile/terms/tr/">Kullanım koşulları (Türkçe)</a>
      <a class="btn btn-line" href="/wayfile/help/">Wayfile help</a>
    </div>
  </div>
</section>
""", doc=False, hero_cls="page-hero tall")

# ---------- Rackside ----------
RS_SHOWCASE = """<div class="showcase-band"><div class="wrap showcase" id="closer">
  <div class="stage">
    <div class="stage-head">
      <div class="stage-title"><img src="/assets/rackside.png" alt="" width="44" height="44"><div><b>A closer look at Rackside</b><small>Tap a number to see what it does</small></div></div>
      <div class="seg" role="tablist">
        <button role="tab" aria-selected="true" data-view="v-guide">Switch handbook</button>
        <button role="tab" aria-selected="false" data-view="v-panel">Front panel</button>
      </div>
    </div>
    <div class="view wide" id="v-guide">
      <div class="screen">
        <img src="/assets/rackside-workshop.jpg" alt="Rackside switch workshop with the Moxa handbook open" width="1320" height="860">
        <button class="hot" data-i="1" style="left:20%;top:19.5%" aria-label="1">1</button>
        <button class="hot" data-i="2" style="left:29%;top:31.6%" aria-label="2">2</button>
        <button class="hot" data-i="3" style="left:9%;top:49.5%" aria-label="3">3</button>
        <button class="hot" data-i="4" style="left:44%;top:64%" aria-label="4">4</button>
      </div>
      <ol class="notes">
        <li><button data-i="1"><span class="n">01</span><span><b>Pick the brand</b><span class="t">Commands, port names, lights and fixes all follow it.</span></span></button></li>
        <li><button data-i="2"><span class="n">02</span><span><b>Six tools, one place</b><span class="t">Handbook, faults, connect, DHCP, ping sweep, front panel.</span></span></button></li>
        <li><button data-i="3"><span class="n">03</span><span><b>Factory facts</b><span class="t">Default IP, login, console speed and how to reset.</span></span></button></li>
        <li><button data-i="4"><span class="n">04</span><span><b>Commands by task</b><span class="t">Fill in the blanks, send to the switch or copy.</span></span></button></li>
      </ol>
    </div>
    <div class="view wide" id="v-panel" hidden>
      <div class="screen">
        <img src="/assets/rackside-panel.jpg" alt="Rackside showing a switch's ports live" width="1320" height="860">
        <button class="hot" data-i="1" style="left:43%;top:46.5%" aria-label="1">1</button>
        <button class="hot" data-i="2" style="left:17%;top:54.8%" aria-label="2">2</button>
        <button class="hot" data-i="3" style="left:16%;top:64.5%" aria-label="3">3</button>
        <button class="hot" data-i="4" style="left:48%;top:75%" aria-label="4">4</button>
      </div>
      <ol class="notes">
        <li><button data-i="1"><span class="n">01</span><span><b>Read only</b><span class="t">Reads the switch over SNMP and changes nothing on it.</span></span></button></li>
        <li><button data-i="2"><span class="n">02</span><span><b>Who is it?</b><span class="t">Name, model and firmware, straight from the device.</span></span></button></li>
        <li><button data-i="3"><span class="n">03</span><span><b>Ports at a glance</b><span class="t">Linked, busy, errors, just reconnected or no cable.</span></span></button></li>
        <li><button data-i="4"><span class="n">04</span><span><b>Click a port</b><span class="t">Its details and the commands for that port.</span></span></button></li>
      </ol>
    </div>
  </div>
</div></div>"""

# Rackside front panel demo: 24 copper ports and 4 fiber slots with made-up states, read on hover.
RS_PLAN = "busy link busy off link busy err link off busy link off link busy flap link off off busy link link off busy link".split()
RS_SFP = ["busy", "link", "off", "off"]
RS_WORDS = {
    "link": ["Linked", "A cable is in and the link is up, <em>1 Gbit/s, full duplex.</em>"],
    "busy": ["Linked, busy", "Traffic is passing right now. <em>The activity light flickers with it.</em>"],
    "err": ["Errors growing", "Errors keep rising on this port. <em>Check the cable or the patch panel first.</em>"],
    "flap": ["Just reconnected", "The link dropped and came back a moment ago. <em>Worth watching if it repeats.</em>"],
    "off": ["No cable", "Nothing is plugged in, or the device on the other end is off."],
    "fiber": ["", "Fiber light <em>−5.2 dBm</em>, healthy."],
}
import json as _json, html as _h
def _port(n, st, fiber=False):
    label = f"SFP {n}" if fiber else f"Port {n}"
    f = ' data-fiber="1"' if fiber else ""
    return f'<button class="port" data-s="{st}"{f} aria-label="{label}"><i class="l"></i><i class="a"></i><span class="n">{"SFP " if fiber else ""}{n}</span></button>'
RS_PANEL = f"""<section class="block" id="panel">
  <div class="wrap">
    <div class="head-center up"><h2>Every port, read at a glance</h2><p>This is the kind of front panel Rackside draws from a live switch over SNMP. Point at a port, or tap it, to read it the way Rackside does.</p></div>
    <div class="chassis" data-words="{_h.escape(_json.dumps(RS_WORDS, ensure_ascii=False))}">
      <i class="ear ear-l"></i><i class="ear ear-r"></i>
      <div class="chassis-top"><span>24-port managed switch, demo data</span><span class="pwr">Power</span></div>
      <div class="bank"><div class="cu">{"".join(_port(i + 1, st) for i, st in enumerate(RS_PLAN))}</div><div class="fi">{"".join(_port(25 + i, st, True) for i, st in enumerate(RS_SFP))}</div></div>
      <div class="readout" aria-live="polite"><b>Port 1</b><span></span></div>
    </div>
    <ul class="legend"><li class="lg">Linked</li><li class="lg">Busy, the activity light flickers</li><li class="lr">Errors growing</li><li class="ly">Just reconnected</li><li>No cable</li></ul>
    <p class="panel-note">Demo data, not a real device. On a live switch Rackside only reads, and changes nothing.</p>
  </div>
</section>"""

RS_BRANDS = ["Cisco", "Huawei", "Moxa", "Planet", "HP / Aruba", "TP-Link", "D-Link", "Hirschmann", "Siemens", "MikroTik", "Ubiquiti"]

page("/rackside/", "Rackside – Network field kit for Windows",
     "Rackside is the all-in-one network field kit for Windows: switch know-how for 11 brands, a built-in SSH, Telnet and console terminal, live switch ports, DHCP and ping tools, and one-click PC fixes. No install, no internet needed.",
     f"""    <img class="app-icon flat" src="/assets/rackside.png" alt="" width="88" height="88">
    <h1>Rackside</h1>
    <p class="lead">The network field kit that fits in your pocket. Walk up to any rack cabinet, plug in, and know exactly what to do, from the first ping to the last port.</p>
    <span class="status">In field testing · Windows 10 and 11</span>""",
     f"""
{RS_SHOWCASE}

<section class="block">
  <div class="wrap intro">
    <div><p class="kicker">Why Rackside</p><h2>One tool instead of a whole toolbag</h2></div>
    <div>
      <p class="big">A switch handbook, a terminal, a network scanner, a DHCP planner and a PC repair kit, working together in a single window.</p>
      <p>Pick a brand once and everything adapts: the commands, the port names, the meaning of every light and the steps to fix what is wrong. No manuals to dig up, no forum threads, no guesswork. Just unzip it on a laptop or a USB stick and you are ready, even in a cabinet room with no internet at all.</p>
    </div>
  </div>
</section>

<section class="block soft" id="features">
  <div class="wrap">
{head_center("What it does", "From an unknown switch to a working network", "Tap a card to see the details.")}
{more_cards([
    ("rack", "Switch know-how, built in", "11 brands, from factory settings to fixes.",
     ["Default IP, login, web address, console speed and reset steps at a glance.",
      "Current and older model series side by side, with what changes between generations.",
      "228 ready commands sorted by task. Commands that change settings are clearly marked."]),
    ("term", "A smarter terminal", "SSH, Telnet and the console cable in one place.",
     ["Long --More-- output scrolls by itself.", "Send any handbook command with your values already filled in.",
      "Keep a full log of every session with one click."]),
    ("shield", "Sure it's the right switch", "A step-by-step connection check.",
     ["Ping, management ports, maker from the MAC address, SNMP identity and login banner, in seconds.",
      "Warns you instantly when the device is not the brand you expect."]),
    ("pulse", "Switch health at a glance", "Port errors, fiber light and ring state, live.",
     ["Growing errors and ports that just dropped jump out in color.",
      "Fiber light in dBm, temperature and spanning tree status.",
      "Back up the configuration over SSH or TFTP and compare any two versions line by line."]),
    ("wifi", "Everyday cabinet tools", "DHCP, flush and ping sweep, ready when you are.",
     ["Plan a DHCP pool and get the exact commands for your switch.",
      "See whether a PC gets an address, then release, renew and flush DNS.",
      "Ping a whole range at once and see who answers, with MAC address and maker."]),
    ("pc", "And every PC around it", "One-click fixes for everyday Windows problems.",
     ["IP settings, shared folders, printers, Outlook, users and USB storage.",
      "A full health check in one click, plus drivers, disk space and hardware inventory reports.",
      "Find the PCs on the network and manage them remotely."]),
])}
  </div>
</section>

<section class="block" id="screens">
  <div class="wrap">
{head_center("Screens", "At its best when something is not working")}
    <div class="shots">
      <figure class="shot-card"><img src="/assets/rackside-crisis.jpg" alt="Fault cards with steps and commands for a Moxa switch" width="1320" height="860" loading="lazy">
        <figcaption><b>Faults and emergencies</b>33 real-world scenarios, from a broken ring to a forgotten password or PCs without an address, each with clear steps and ready commands.</figcaption></figure>
      <figure class="shot-card"><img src="/assets/rackside-lights.jpg" alt="Light simulator showing what each switch light means" width="420" height="324" loading="lazy">
        <figcaption><b>Read the lights like a pro</b>Every brand's lights blink just like the real device: healthy, busy, in trouble or dark. Pick a state and see what each light is telling you.</figcaption></figure>
    </div>
    <p class="center mt" style="color:var(--muted)">Screenshots show demo data. The interface is in Turkish for now.</p>
  </div>
</section>

{RS_PANEL}

<section class="block soft" id="safe">
  <div class="wrap split">
    <div>
      <p class="kicker">Safe on a live network</p>
      <h2>Looks first, changes only when you say so</h2>
      <ul class="ticks">
        <li>Checks, the front panel, health and ping only read. Nothing on the switch changes.</li>
        <li>Any command that changes settings waits for your OK, and reset or erase commands warn you twice.</li>
        <li>A temporary IP for reaching a new switch is checked for conflicts first and removed automatically.</li>
        <li>Switch passwords stay in Windows' own Credential Manager.</li>
        <li>No account, no cloud, nothing sent anywhere.</li>
      </ul>
    </div>
    <figure class="shot-card"><img src="/assets/rackside-verify.jpg" alt="Connection check results, step by step" width="430" height="292" loading="lazy">
      <figcaption><b>Connection check</b>Know you are talking to the right switch before you type a single command, with a clear verdict at the end.</figcaption></figure>
  </div>
</section>

<section class="block" id="brands">
  <div class="wrap">
{head_center("Brands", "Speaks the language of 11 switch brands", "Brand names belong to their owners. Rackside is not affiliated with any of them.")}
    <ul class="brand-chips" translate="no">{"".join(f"<li>{b}</li>" for b in RS_BRANDS)}</ul>
  </div>
</section>

<section class="block soft">
  <div class="wrap">
{head_center("Details", "Good to know")}
    <div class="facts-row">
      <div><strong>Windows 10 and 11</strong><span>64-bit. Nothing to install: unzip and run, even from a USB stick.</span></div>
      <div><strong>Works offline</strong><span>Every handbook and every tool works without internet.</span></div>
      <div><strong>In field testing</strong><span>Proving itself on real switches right now. Turkish interface for now.</span></div>
    </div>
    <p class="center mt"><a class="more-link" href="/contact/">Questions or want early access? Get in touch {ARROW}</a></p>
  </div>
</section>
""", doc=False, hero_cls="page-hero tall")

# ---------- Support, contact and per-app help ----------
MAIL = "info@acapplabs.com"


def mailto(subject):
    return f"mailto:{MAIL}?subject={subject.replace(' ', '%20')}"


page("/support/", "Support – AC App Labs",
     "Help for every AC App Labs app and game, common questions, and how to reach us.",
     """    <p class="eyebrow">AC App Labs</p>
    <h1>How can we <span>help?</span></h1>
    <p class="lead">Choose your app for its own help pages, or read the common questions below.</p>""",
     f"""
<section class="block">
  <div class="wrap">
{head_center("Choose your app", "Help for each of our apps")}
    <div class="cards">
      <a class="card link-card" href="/wayfile/help/">{ico("folder")}<h3>Wayfile</h3><p>File manager for Android: questions, tips, privacy policy and terms.</p><span class="more-link">Wayfile help {ARROW}</span></a>
      <a class="card link-card" href="/apps/#game">{ico("game")}<h3>PC game</h3><p>In design and testing, coming to Steam. Its help pages open at launch.</p><span class="more-link">About the game {ARROW}</span></a>
      <a class="card link-card" href="/apps/#android">{ico("phone")}<h3>New Android app</h3><p>In design and testing. Its help pages open at launch.</p><span class="more-link">About the app {ARROW}</span></a>
    </div>
  </div>
</section>

<section class="block soft">
  <div class="wrap" style="max-width:860px">
{head_center("Common questions", "About AC App Labs")}
    <details class="faq" open><summary>How do I contact you?</summary>
    <p>Write to <a href="mailto:{MAIL}">{MAIL}</a>, or use the <a href="/contact/">contact page</a> to start an email with the right subject. You can write in English or Turkish.</p></details>
    <details class="faq"><summary>How do I report a bug?</summary>
    <p>Email us with the app's name and version, your phone or computer model, its system version, and what you did just before the problem. A screenshot helps a lot.</p></details>
    <details class="faq"><summary>Do your apps collect my data?</summary>
    <p>Each app has its own privacy policy that says exactly what happens. Wayfile keeps your files on your phone; its free version shows Google ads, and Google collects some device data for them. See <a href="/wayfile/privacy/">Wayfile's privacy policy</a>.</p></details>
    <details class="faq"><summary>I found a security problem. What should I do?</summary>
    <p>Please tell us privately first: see <a href="/security/#report">how to report a security issue</a>.</p></details>
    <details class="faq"><summary>Which languages do you support?</summary>
    <p>Wayfile is available in 14 languages. Our website is in English and Turkish.</p></details>
  </div>
</section>

<section class="cta">
  <div class="wrap">
    <h2>Still need help?</h2>
    <p>Write to us and tell us which app it is about.</p>
    <a class="btn btn-white" href="/contact/">Contact us {ARROW}</a>
  </div>
</section>
""", doc=False)

CONTACT = [
    ("users", "App support", "Something not working in one of our apps? Tell us which app, your device and what happened.", "Support request"),
    ("heart", "Feedback and ideas", "A feature you would like, or something we could do better.", "Feedback"),
    ("rocket", "Business and press", "Partnerships, press questions or anything else about the studio.", "Business"),
    ("shield", "Security report", "Found a security problem? Tell us privately first, with how to reproduce it.", "Security report"),
]
page("/contact/", "Contact – AC App Labs",
     "Contact AC App Labs: app support, feedback, business, press and security reports.",
     f"""    <p class="eyebrow">Contact</p>
    <h1>Get in <span>touch</span></h1>
    <p class="lead">Questions, ideas, feedback or business: write to us. We read every message.</p>
    <div class="actions"><a class="btn btn-white" href="mailto:{MAIL}">{MAIL}</a></div>""",
     f"""
<section class="block">
  <div class="wrap">
{head_center("What is it about?", "Pick a topic to start your email", "Each one opens your email app with the right subject, so your message reaches the right place faster.")}
    <div class="cards two">
{chr(10).join(f'      <a class="card link-card" href="{mailto(s)}">{ico(i)}<h3>{h}</h3><p>{d}</p><span class="more-link">Write to us {ARROW}</span></a>' for i, h, d, s in CONTACT)}
    </div>
  </div>
</section>

<section class="block soft">
  <div class="wrap intro">
    <div><p class="kicker">Good to know</p><h2>Before you write</h2></div>
    <div>
      <ul class="ticks">
        <li>You can write in English or Turkish.</li>
        <li>We aim to reply within a few working days.</li>
        <li>Never send us passwords, card numbers or ID documents. We will never ask for them.</li>
        <li>Many answers are already in <a class="more-link" href="/support/">Support</a> and each app's help page.</li>
      </ul>
    </div>
  </div>
</section>
""", doc=False)

page("/wayfile/help/", "Wayfile – Help",
     "Help for Wayfile, the file manager for Android: common questions, tips and how to reach us.",
     """    <p class="eyebrow">Wayfile</p>
    <h1>Help</h1>
    <p class="lead">Answers to common questions about Wayfile.</p>""",
     f"""
  <h2>Common questions</h2>
  <details class="faq" open><summary>How do I send files to my computer?</summary>
  <p>Connect the phone and the computer to the same Wi-Fi. In Wayfile, open <em>PC transfer</em>, type the address it shows into the computer's browser, enter the PIN and approve the connection on the phone. Nothing needs to be installed on the computer.</p></details>
  <details class="faq"><summary>The PC page does not open.</summary>
  <p>Check that both devices are on the same Wi-Fi; connections over mobile data are refused on purpose. Type the address exactly as Wayfile shows it, including the number after the colon. Some guest and public networks block devices from seeing each other; try your home network.</p></details>
  <details class="faq"><summary>Where do files from my computer go?</summary>
  <p>To <code>Download/Wayfile/Computer</code> by default. The PC transfer screen shows the folder and lets you pick another one.</p></details>
  <details class="faq"><summary>Transfers stop when the screen is off.</summary>
  <p>Some phones pause apps to save battery. Wayfile's settings have a battery guide with the steps for Xiaomi, Samsung, Huawei, OPPO, vivo and others.</p></details>
  <details class="faq"><summary>How do I get a deleted file back?</summary>
  <p>Deleted items go to the recycle bin first. Open the recycle bin from the side menu and restore the item. Right after deleting, you can also tap Undo.</p></details>
  <details class="faq"><summary>Does Wayfile upload my files anywhere?</summary>
  <p>No. Files only leave your phone when you send them: to your own computer, your network storage or an app you choose. See the <a href="/wayfile/privacy/">privacy policy</a>.</p></details>
  <details class="faq"><summary>How do I remove the ads?</summary>
  <p>A one-time Pro purchase inside the app removes them.</p></details>
  <details class="faq"><summary>Not sure what a feature does?</summary>
  <p>Tap the ⓘ button on a home screen tile. More tips are on the <a href="/wayfile/#tips">Wayfile page</a>.</p></details>

  <h2>Still need help?</h2>
  <div class="notice">
    <p>Write to <a href="{mailto("Wayfile support")}">{MAIL}</a> with your phone model, Android version and Wayfile's version (Settings &gt; About).</p>
  </div>
""")

import html as H, re

def inline(t):
    t = H.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"(https://[^\s<]+)", r'<a href="\1">\1</a>', t)
    return t

def md(src):
    lines = src.split("\n---\n")[1].strip().split("\n")
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1; continue
        if l.startswith("## "):
            out.append(f"  <h2>{inline(l[3:])}</h2>"); i += 1
        elif l.startswith("- "):
            out.append('  <ul class="ticks">')
            while i < len(lines) and lines[i].startswith("- "):
                out.append(f"    <li>{inline(lines[i][2:])}</li>"); i += 1
            out.append("  </ul>")
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            out.append('  <div class="table-wrap"><table>')
            out.append("    <tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>")
            for r in rows[2:]:
                out.append("    <tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("  </table></div>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("## ", "- ", "|")):
                para.append(inline(lines[i])); i += 1
            out.append("  <p>" + "<br>\n  ".join(para) + "</p>")
    return "\n".join(out)

DATE_EN, DATE_TR = "28 October 2026", "28 Ekim 2026"
en = (TASARIM / "GIZLILIK_POLITIKASI_EN.md").read_text(encoding="utf-8").replace("[publication date]", DATE_EN)
tr = (TASARIM / "GIZLILIK_POLITIKASI_TASLAK.md").read_text(encoding="utf-8").split("\n## Kullanıcının metninde")[0].replace("[yayın tarihi]", DATE_TR)
en_body = md(en).replace("<p><strong>PRIVACY POLICY</strong><br>\n  ", "<p class=\"meta\">", 1)
tr_body = md(tr + "\n---\n").replace("<p><strong>GİZLİLİK POLİTİKASI</strong><br>\n  ", "<p class=\"meta\">", 1)
en_note = en.split("\n---\n")[2].strip()
page("/wayfile/privacy/", "Wayfile – Privacy policy",
     "Privacy policy for Wayfile, the file manager for Android by AC App Labs.",
     """  <p class="eyebrow">Wayfile</p>
  <h1>Privacy policy</h1>
  <p class="lead"><a class="lang-link" href="/wayfile/privacy/tr/" hreflang="tr" lang="tr">Türkçe</a></p>""",
     en_body + f'\n  <p class="meta">{inline(en_note)}</p>')
page("/wayfile/privacy/tr/", "Wayfile – Gizlilik politikası",
     "AC App Labs tarafından geliştirilen Android dosya yöneticisi Wayfile'ın gizlilik politikası.",
     """  <p class="eyebrow">Wayfile</p>
  <h1>Gizlilik politikası</h1>
  <p class="lead"><a class="lang-link" href="/wayfile/privacy/" hreflang="en" lang="en">English</a></p>""",
     tr_body + '\n  <p class="meta">Bu Türkçe metin kolaylık için sunulan bir çeviridir; İngilizce metinle farklılık olursa <a href="/wayfile/privacy/">İngilizce metin</a> geçerlidir.</p>',
     lang="tr")


ten = (TASARIM / "KULLANIM_KOSULLARI_EN.md").read_text(encoding="utf-8").replace("[publication date]", DATE_EN)
ttr = (TASARIM / "KULLANIM_KOSULLARI_TASLAK.md").read_text(encoding="utf-8").replace("[yayın tarihi]", DATE_TR)
page("/wayfile/terms/", "Wayfile – Terms of use",
     "Terms of use for Wayfile, the file manager for Android by AC App Labs.",
     """  <p class="eyebrow">Wayfile</p>
  <h1>Terms of use</h1>
  <p class="lead"><a class="lang-link" href="/wayfile/terms/tr/" hreflang="tr" lang="tr">Türkçe</a></p>""",
     md(ten).replace("<p><strong>TERMS OF USE</strong><br>\n  ", "<p class=\"meta\">", 1)
     + f'\n  <p class="meta">{inline(ten.split(chr(10) + "---" + chr(10))[2].strip())}</p>')
page("/wayfile/terms/tr/", "Wayfile – Kullanım koşulları",
     "AC App Labs tarafından geliştirilen Android dosya yöneticisi Wayfile'ın kullanım koşulları.",
     """  <p class="eyebrow">Wayfile</p>
  <h1>Kullanım koşulları</h1>
  <p class="lead"><a class="lang-link" href="/wayfile/terms/" hreflang="en" lang="en">English</a></p>""",
     md(ttr).replace("<p><strong>KULLANIM KOŞULLARI</strong><br>\n  ", "<p class=\"meta\">", 1)
     + '\n  <p class="meta">Bu Türkçe metin kolaylık için sunulan bir çeviridir; İngilizce metinle farklılık olursa <a href="/wayfile/terms/">İngilizce metin</a> geçerlidir.</p>',
     lang="tr")


import json
libs = json.loads((TASARIM.parent / "app/src/main/assets/licenses/libraries.json").read_text(encoding="utf-8"))
rows = []
for l in libs:
    lic = H.escape(l["license"])
    if l.get("licenseUrl"):
        lic = f'<a href="{H.escape(l["licenseUrl"])}">{lic}</a>'
    name = H.escape(l["id"])
    if l.get("url"):
        name = f'<a href="{H.escape(l["url"])}">{name}</a>'
    rows.append(f"    <tr><td>{name}</td><td>{H.escape(l['version'])}</td><td>{lic}</td></tr>")
notices = [l for l in libs if l.get("notice") or l.get("copyright")]
notice_html = "\n".join(
    f"  <h3>{H.escape(l['id'])}</h3>\n  <pre>{H.escape(chr(10).join(x for x in (l.get('copyright'), l.get('notice')) if x))}</pre>"
    for l in notices)
page("/wayfile/licenses/", "Wayfile – Open-source licenses",
     "Open-source libraries used in Wayfile and their licenses.",
     """  <p class="eyebrow">Wayfile</p>
  <h1>Open-source licenses</h1>
  <p class="lead">Wayfile is built with these libraries. Thanks to their authors.</p>""",
     f"""  <p>{len(libs)} libraries, generated from the app's build. The same list, with the full license texts, is in the app under Settings &gt; About &gt; Open-source licenses.</p>
  <div class="table-wrap"><table class="lib-table">
    <thead><tr><th>Library</th><th>Version</th><th>License</th></tr></thead>
    <tbody translate="no">
{chr(10).join(rows)}
    </tbody>
  </table></div>
  <h2>Notices</h2>
  <div translate="no">
{notice_html}
  </div>
  <h2>License texts</h2>
  <p translate="no"><a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a> · <a href="https://opensource.org/license/mit">MIT License</a> · <a href="https://opensource.org/license/bsd-3-clause">BSD 3-Clause License</a></p>
""")


# Report every English string that still has no Turkish translation.
if MISSING:
    seen = set()
    for path, k in MISSING:
        if k not in seen:
            seen.add(k)
            print("MISSING TR", path, repr(k))
    print(len(seen), "strings still need Turkish")
