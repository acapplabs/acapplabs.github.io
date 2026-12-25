// Shared by every page: menus, footer year, the hero network, scroll effects, the showcase and Rackside's front panel.
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const y = document.getElementById('y');
if (y) y.textContent = new Date().getFullYear();

// ---------- Apps panel and the mobile menu ----------
const megaBtn = document.querySelector('[aria-controls="mega"]');
const mega = document.getElementById('mega');
const burger = document.querySelector('.burger');
const menu = document.getElementById('menu');
function setMega(open) { megaBtn.setAttribute('aria-expanded', open); mega.classList.toggle('open', open); }
function closeMenu() { menu.classList.remove('open'); burger.setAttribute('aria-expanded', false); }
megaBtn.addEventListener('click', e => { e.stopPropagation(); setMega(!mega.classList.contains('open')); });
burger.addEventListener('click', e => {
  e.stopPropagation();
  const open = !menu.classList.contains('open');
  menu.classList.toggle('open', open);
  burger.setAttribute('aria-expanded', open);
});
document.addEventListener('click', e => {
  if (!mega.contains(e.target)) setMega(false);
  if (!menu.contains(e.target)) closeMenu();
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') { setMega(false); closeMenu(); } });
menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { setMega(false); closeMenu(); }));

// ---------- Hero network: grid points, light packets wandering freely, code words left along their trails, pointer spotlight ----------
document.querySelectorAll('canvas.net').forEach(cv => {
  const cx = cv.getContext('2d'), host = cv.parentElement;
  const G = 34, COLORS = ['#ffc21f', '#34d399', '#4f5bea', '#9b45e0', '#ff3d7f'];
  const CODE = ['const', 'async', 'await', 'return', 'build()', 'git push', 'commit', 'if (ok)', '=>', '{ }', '</>', 'null', 'true', 'fun', 'val',
    'import', 'while', 'try', 'catch', 'test()', 'ping', 'SNMP', '200 OK', '.apk', 'gradle', 'kotlin', 'python', 'translate', 'deploy', '0xFF',
    'v1.0', 'fix:', 'merge', 'let i = 0', 'i++', 'render()', 'debug', 'release', 'onCreate()', 'git tag', 'utf-8', '127.0.0.1'];
  const TRAIL = 120, rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)];
  // Winter: some of the words left on the trails turn seasonal, and the home hero grows a tree (below).
  const winter = document.documentElement.classList.contains('winter'), today = new Date();
  const WINTER = ['gifts.ship()', 'unwrap()', 'warm = true', 'joy++', `new Year(${today.getFullYear() + (today.getMonth() === 11 ? 1 : 0)})`, 'cocoa.brew()',
    'git checkout home', 'merge(family)', 'home = 127.0.0.1', 'while (cold) hug()', 'lights.on()', 'wish.send()'];
  const tree = winter && host.classList.contains('home') ? { pk: [], wait: 0, flash: 0 } : null;
  const want = () => tree ? Math.max(4, Math.round(w / 170)) : Math.max(7, Math.round(w / 90));
  let w = 0, h = 0, cols = 0, rows = 0, packets = [], words = [], mx = -999, my = -999, last = 0, time = 0, visible = true;
  function size() {
    const dpr = Math.min(2, devicePixelRatio || 1);
    w = cv.clientWidth; h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    cols = Math.ceil(w / G) + 1; rows = Math.ceil(h / G) + 1;
    if (tree) layoutTree();
  }
  // ---- Winter tree: a tree topology, the network kind. The studio's star is the root; light packets run down the
  // links and light each node they pass like an ornament; a small rack is the trunk, with presents beside it.
  function layoutTree() {
    // It stands in the free corner under the headline, beside the paragraph and buttons, so it never sits on the words.
    // Where there is no such corner (phones, narrow windows) the hero grows a little and the tree stands under the buttons.
    // The headline's second line is short, so the star may rise beside it: measured by the words themselves.
    const hb = cv.getBoundingClientRect(), box = sel => host.querySelector(sel)?.getBoundingClientRect();
    const words = el => { if (!el) return null; const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
    // Heights from the line boxes, not the words: the words slide up into them while the page opens.
    const rows = [...host.querySelectorAll('h1 .ln')], lines = rows.map(l => words(l.firstElementChild)), lead = box('.lead'), acts = box('.actions > :last-child');
    const top = rows[0] ? rows[0].getBoundingClientRect().bottom - hb.top + 40 : h * .35;
    const left = Math.max(lead ? lead.right : 0, acts ? acts.right : 0, lines[1] ? lines[1].right : 0) - hb.left + 48;
    const below = w - left - 28 < 230 || h - 64 - top < 230;
    if (host.classList.contains('tree-below') !== below) { host.classList.toggle('tree-below', below); size(); return; }
    const x1 = below ? 24 : left, y1 = below ? (acts ? acts.bottom - hb.top + 34 : h - 330) : top;
    const room = w - x1 - (below ? 24 : 28), tall = h - (below ? 26 : 64) - y1;
    const R = Math.max(5, Math.min(8, Math.round(tall / 58)));
    let dy = tall / (R + 1.9);
    const dx = Math.min(dy * .8, room / (R + 1.6));
    dy = Math.min(dy, dx * 1.5);
    const x0 = x1 + room / 2, sy = y1 + (tall - dy * (R + 1.9)) / 2 + dy * .75;
    const star = { x: x0, y: sy, kids: [] }, nodes = [], links = [];
    let prev = [star];
    for (let r = 0; r < R; r++) {
      const row = [];
      for (let k = 0; k <= r + 1; k++) row.push({ x: x0 + (k - (r + 1) / 2) * dx, y: sy + dy * (r + 1), kids: [], glow: 0, c: pick(COLORS), ph: rnd(0, 6.283) });
      // The star feeds the whole first row; below, each node feeds the two under it.
      prev.forEach((p, k) => (p === star ? row : [row[k], row[k + 1]]).forEach(q => { p.kids.push(q); links.push([p, q]); }));
      nodes.push(...row); prev = row;
    }
    const by = sy + dy * R, rw = dx * 1.15, rh = dy * .95;
    const rack = { x: x0 - rw / 2, y: by + dy * .3, w: rw, h: rh };
    const g = dy * .55, gy = rack.y + rh;
    const gifts = [[-rw / 2 - g * 1.15, g, '#ff3d7f'], [-rw / 2 - g * 1.9, g * .7, '#4f5bea'], [rw / 2 + g * .15, g * .85, '#34d399'], [rw / 2 + g * 1.12, g * .62, '#9b45e0']]
      .map(([ox, s, c]) => ({ x: x0 + ox, y: gy - s, s, c }));
    Object.assign(tree, { star, nodes, links, rack, gifts, starR: dy * .62, alpha: 1, pk: [] });
  }
  function stepTree(dt) {
    tree.nodes.forEach(n => n.glow = Math.max(0, n.glow - dt * .8));
    tree.flash = Math.max(0, tree.flash - dt * 1.6);
    if ((tree.wait -= dt) < 0 && tree.pk.length < 14) {
      const a = tree.star;
      tree.pk.push({ a, b: pick(a.kids), t: 0, c: pick(COLORS) });
      tree.wait = rnd(.22, .55);
    }
    tree.pk.forEach(p => {
      p.t += dt * 1.7;
      if (p.t < 1) return;
      p.b.glow = 1; p.b.c = p.c;
      if (p.b.kids.length) { p.a = p.b; p.b = pick(p.b.kids); p.t -= 1; } else { p.done = true; tree.flash = 1; }
    });
    tree.pk = tree.pk.filter(p => !p.done);
  }
  function drawTree() {
    const T = tree, A = T.alpha, s = T.star, R = T.starR, pulse = .5 + .5 * Math.sin(time * 1.7);
    cx.lineCap = 'round';
    cx.globalAlpha = .2 * A; cx.strokeStyle = '#c3c9ec'; cx.lineWidth = 1;
    cx.beginPath(); T.links.forEach(([a, b]) => { cx.moveTo(a.x, a.y); cx.lineTo(b.x, b.y); }); cx.stroke();
    T.pk.forEach(p => {
      const x = p.a.x + (p.b.x - p.a.x) * p.t, y = p.a.y + (p.b.y - p.a.y) * p.t, t0 = Math.max(0, p.t - .5);
      cx.globalAlpha = .75 * A; cx.strokeStyle = p.c; cx.lineWidth = 1.6;
      cx.beginPath(); cx.moveTo(p.a.x + (p.b.x - p.a.x) * t0, p.a.y + (p.b.y - p.a.y) * t0); cx.lineTo(x, y); cx.stroke();
      cx.globalAlpha = A; cx.shadowColor = p.c; cx.shadowBlur = 12; cx.fillStyle = '#fff';
      cx.beginPath(); cx.arc(x, y, 2.1, 0, 6.283); cx.fill(); cx.shadowBlur = 0;
    });
    // Ornaments: each node glows softly in its own colour; a passing packet, or the pointer nearby, lights it up.
    T.nodes.forEach(n => {
      const near = Math.max(0, 1 - Math.hypot(n.x - mx, n.y - my) / 110);
      const L = Math.min(1, Math.max(n.glow, (.5 + .5 * Math.sin(time * 1.3 + n.ph)) * .4) + near * .7);
      cx.globalAlpha = (.45 + L * .55) * A; cx.fillStyle = n.c;
      if (L > .25) { cx.shadowColor = n.c; cx.shadowBlur = 5 + L * 13; }
      cx.beginPath(); cx.arc(n.x, n.y, 1.9 + L * 2.2, 0, 6.283); cx.fill(); cx.shadowBlur = 0;
    });
    // The trunk: a two-unit rack whose lights blink, and flash when a packet comes home.
    const r = T.rack;
    cx.globalAlpha = A; cx.fillStyle = '#111943'; cx.strokeStyle = '#34408a'; cx.lineWidth = 1.2;
    cx.beginPath(); cx.rect(r.x, r.y, r.w, r.h); cx.fill(); cx.stroke();
    cx.beginPath(); cx.moveTo(r.x + 3, r.y + r.h / 2); cx.lineTo(r.x + r.w - 3, r.y + r.h / 2); cx.stroke();
    for (let u = 0; u < 2; u++) for (let i = 0; i < 3; i++) {
      const on = T.flash > .4 || Math.sin(time * (5 + i) + u * 2.3 + i * 1.7) > .3;
      cx.fillStyle = on ? (i === 2 ? '#ffc21f' : '#34d399') : '#252f68';
      cx.fillRect(r.x + r.w * .18 + i * r.w * .16, r.y + r.h * (u ? .7 : .2), Math.max(2, r.w * .09), Math.max(2, r.h * .1));
    }
    // Presents: outlined boxes with a ribbon and a bow, in the studio's colours.
    T.gifts.forEach(g => {
      cx.globalAlpha = A; cx.fillStyle = '#0d1438'; cx.strokeStyle = g.c; cx.lineWidth = 1.4;
      cx.beginPath(); cx.rect(g.x, g.y, g.s, g.s); cx.fill(); cx.stroke();
      cx.globalAlpha = .7 * A; cx.strokeStyle = '#ffd65c'; cx.lineWidth = 1.2;
      cx.beginPath(); cx.moveTo(g.x + g.s / 2, g.y); cx.lineTo(g.x + g.s / 2, g.y + g.s); cx.moveTo(g.x, g.y + g.s * .45); cx.lineTo(g.x + g.s, g.y + g.s * .45); cx.stroke();
      cx.beginPath(); cx.ellipse(g.x + g.s / 2 - 3.2, g.y - 2.4, 3.4, 2.2, -.5, 0, 6.283); cx.ellipse(g.x + g.s / 2 + 3.2, g.y - 2.4, 3.4, 2.2, .5, 0, 6.283); cx.stroke();
    });
    // The root: the four-pointed star of the studio's logo, breathing slowly, brighter when a packet lands.
    const halo = cx.createRadialGradient(s.x, s.y, 0, s.x, s.y, R * 3.2);
    halo.addColorStop(0, 'rgba(255,199,31,.32)'); halo.addColorStop(1, 'rgba(255,199,31,0)');
    cx.globalAlpha = (.6 + pulse * .4) * A; cx.fillStyle = halo;
    cx.beginPath(); cx.arc(s.x, s.y, R * 3.2, 0, 6.283); cx.fill();
    const fill = cx.createLinearGradient(s.x - R, s.y - R, s.x + R, s.y + R);
    fill.addColorStop(0, '#fff085'); fill.addColorStop(.45, '#ffc71f'); fill.addColorStop(1, '#e68a00');
    cx.globalAlpha = A; cx.fillStyle = fill; cx.shadowColor = '#ffc21f'; cx.shadowBlur = 14 + pulse * 12 + T.flash * 10;
    const k = R * (1 + pulse * .06), q = k * .34;
    cx.beginPath();
    [[0, -k], [q * .71, -q * .71], [k, 0], [q * .71, q * .71], [0, k], [-q * .71, q * .71], [-k, 0], [-q * .71, -q * .71]].forEach(([px, py]) => cx.lineTo(s.x + px, s.y + py));
    cx.closePath(); cx.fill(); cx.shadowBlur = 0; cx.globalAlpha = 1;
  }
  // A packet starts anywhere (or just outside an edge) and steers on its own: its turn rate drifts, so the path curves and loops freely.
  function spawn(anywhere) {
    const z = rnd(.35, 1), edge = Math.floor(Math.random() * 4);
    const x = anywhere ? rnd(0, w) : [rnd(0, w), w + 20, rnd(0, w), -20][edge];
    const y = anywhere ? rnd(0, h) : [-20, rnd(0, h), h + 20, rnd(0, h)][edge];
    const hd = anywhere ? rnd(0, 6.283) : [1.571, 3.142, -1.571, 0][edge] + rnd(-.7, .7);
    packets.push({ x, y, hd, turn: rnd(-1, 1), z, v: 55 + z * 110, c: pick(COLORS), trail: [[x, y]], gone: false, run: rnd(40, 140) });
  }
  function addWord(p) {
    const side = Math.random() < .5 ? -1 : 1, off = rnd(10, 22);
    words.push({ s: pick(CODE), x: p.x + Math.cos(p.hd + 1.571 * side) * off, y: p.y + Math.sin(p.hd + 1.571 * side) * off,
      t: time, life: rnd(3, 4.6), c: Math.random() < .55 ? p.c : '#c3c9ec', fs: Math.round(11 + p.z * 5), al: .35 + p.z * .4 });
    if (winter && Math.random() < .5) words[words.length - 1].s = pick(WINTER);
  }
  function step(dt) {
    time += dt;
    packets.forEach(p => {
      if (!p.gone) {
        p.turn = Math.max(-1.8, Math.min(1.8, p.turn + rnd(-1, 1) * dt * 4));
        p.hd += p.turn * dt;
        const d = p.v * dt;
        p.x += Math.cos(p.hd) * d; p.y += Math.sin(p.hd) * d;
        p.trail.push([p.x, p.y]);
        // Every so often the packet leaves a word behind on its path.
        if ((p.run -= d) < 0) { if (words.length < 16) addWord(p); p.run = rnd(120, 230); }
        if (p.x < -60 || p.x > w + 60 || p.y < -60 || p.y > h + 60) p.gone = true;
      }
      if (p.trail.length > TRAIL || (p.gone && p.trail.length)) p.trail.shift();
    });
    packets = packets.filter(p => !(p.gone && !p.trail.length));
    while (packets.filter(p => !p.gone).length < want()) spawn(false);
    words = words.filter(o => time - o.t < o.life);
    if (tree) stepTree(dt);
  }
  function draw() {
    cx.clearRect(0, 0, w, h);
    for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
      const x = i * G, yy = j * G, k = Math.max(0, 1 - Math.hypot(x - mx, yy - my) / 220);
      cx.fillStyle = `rgba(154,163,208,${.16 + k * .7})`;
      cx.fillRect(x - .9 - k, yy - .9 - k, 1.8 + k * 2, 1.8 + k * 2);
    }
    // Words come up quickly, hold, then fade slowly.
    words.forEach(o => {
      const k = (time - o.t) / o.life;
      cx.globalAlpha = (k < .15 ? k / .15 : 1 - (k - .15) / .85) * o.al;
      cx.fillStyle = o.c; cx.font = `500 ${o.fs}px ui-monospace, Consolas, monospace`;
      cx.fillText(o.s, Math.max(6, Math.min(w - cx.measureText(o.s).width - 6, o.x)), o.y - k * 10);
    });
    cx.lineCap = 'round';
    packets.forEach(p => {
      const t = p.trail, n = t.length;
      cx.strokeStyle = p.c; cx.lineWidth = .8 + p.z * 1.6;
      for (let i = 1; i < n; i++) {
        cx.globalAlpha = Math.pow(i / n, 1.4) * (.45 + p.z * .55);
        cx.beginPath(); cx.moveTo(t[i - 1][0], t[i - 1][1]); cx.lineTo(t[i][0], t[i][1]); cx.stroke();
      }
      cx.globalAlpha = 1;
      if (!p.gone) {
        const r = 1.4 + p.z * 1.4;
        cx.shadowColor = p.c; cx.shadowBlur = 14; cx.fillStyle = '#fff';
        cx.beginPath(); cx.arc(p.x, p.y, r, 0, 6.283); cx.fill(); cx.shadowBlur = 0;
      }
    });
    cx.globalAlpha = 1;
    if (tree) drawTree();
  }
  function frame(ts) {
    const dt = Math.min(.05, (ts - last) / 1000 || 0); last = ts;
    if (visible) { step(dt); draw(); }
    requestAnimationFrame(frame);
  }
  size();
  for (let i = 0; i < want(); i++) spawn(true);
  // The headline's size changes once the web font arrives: place the tree again then.
  if (tree && document.fonts) document.fonts.ready.then(() => { layoutTree(); if (still) draw(); });
  // Reduced motion: run the scene briefly off screen and show one still frame.
  if (still) { for (let i = 0; i < 90; i++) step(.033); draw(); }
  addEventListener('resize', () => { size(); if (still) draw(); });
  host.addEventListener('pointermove', e => { const b = cv.getBoundingClientRect(); mx = e.clientX - b.left; my = e.clientY - b.top; if (still) draw(); });
  host.addEventListener('pointerleave', () => { mx = my = -999; if (still) draw(); });
  new IntersectionObserver(es => es.forEach(e => visible = e.isIntersecting)).observe(cv);
  if (!still) requestAnimationFrame(frame);
});

// ---------- Scroll effects ----------
const once = (el, fn, threshold = .3) => new IntersectionObserver((es, o) => es.forEach(e => {
  if (e.isIntersecting) { fn(e.target); o.unobserve(e.target); }
}), { threshold }).observe(el);

// Headings and blocks lift in once.
document.querySelectorAll('.up').forEach(el => once(el, e => e.classList.add('seen'), .2));

// Numbers count up once (only plain whole numbers; "9–17" stays as written).
document.querySelectorAll('.stats strong').forEach(s => {
  const to = Number(s.textContent);
  if (!Number.isInteger(to) || still) return;
  s.textContent = '0';
  once(s, () => {
    const t0 = performance.now();
    const tick = now => { const k = Math.min(1, (now - t0) / 1400); s.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }, .6);
});

// Test log lines run one after another.
document.querySelectorAll('.log').forEach(log => {
  log.querySelectorAll('li').forEach((li, i) => li.style.transitionDelay = i * .16 + 's');
  once(log, l => l.classList.add('run'), .2);
});

// Who we are: words light up as the paragraph passes through the screen.
const man = document.querySelector('.manifest p');
let words = [];
if (man) {
  man.innerHTML = man.innerHTML.replace(/<em>(.*?)<\/em>|([^\s<]+)/g, (m, em, w) =>
    em ? em.split(' ').map(x => `<span class="wd hl">${x}</span>`).join(' ') : `<span class="wd">${w}</span>`);
  words = [...man.querySelectorAll('.wd')];
}
const heroIn = document.querySelector('.hero.home .wrap');
const panels = [...document.querySelectorAll('.app-panel')];
const roads = [...document.querySelectorAll('.road, .timeline')];
roads.forEach(r => { if (r.classList.contains('timeline')) r.insertAdjacentHTML('afterbegin', '<span class="tl-fill" aria-hidden="true"></span>'); });

function onScroll() {
  const vh = innerHeight;
  if (heroIn) { const sy = scrollY; heroIn.style.transform = `translateY(${sy * -.22}px)`; heroIn.style.opacity = Math.max(0, 1 - sy / (vh * .85)); }
  if (words.length) {
    const b = man.getBoundingClientRect(), p = Math.min(1, Math.max(0, (vh * .85 - b.top) / (b.height + vh * .35)));
    const n = Math.round(p * words.length);
    words.forEach((w, i) => w.classList.toggle('lit', i < n));
  }
  // Stacked app panels: the one underneath shrinks and dims as the next one covers it.
  if (innerWidth > 960) panels.forEach((a, i) => {
    const nx = panels[i + 1]; if (!nx) return;
    const k = Math.min(1, Math.max(0, 1 - (nx.getBoundingClientRect().top - 100) / a.offsetHeight));
    a.style.transform = `scale(${1 - k * .06})`; a.style.filter = `brightness(${1 - k * .45})`;
  });
  roads.forEach(r => {
    const b = r.getBoundingClientRect(), tl = r.classList.contains('timeline');
    const p = Math.min(1, Math.max(0, tl ? (vh * .6 - b.top) / b.height : (vh * .8 - b.top) / (vh * .5)));
    r.style.setProperty('--p', p);
    const items = [...r.querySelectorAll(':scope > li')];
    items.forEach((li, i) => li.classList.toggle('on', tl ? li.getBoundingClientRect().top < vh * .6 : p >= i / items.length + .02));
  });
}
if (still) {
  words.forEach(w => w.classList.add('lit'));
  roads.forEach(r => { r.style.setProperty('--p', 1); r.querySelectorAll(':scope > li').forEach(li => li.classList.add('on')); });
} else {
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);
  onScroll();
}

// ---------- Showcase: tabs and selectable numbers, cycling until the visitor picks one ----------
const views = document.querySelectorAll('.view');
if (views.length) {
  let timer = null;
  const select = (view, i) => view.querySelectorAll('[data-i]').forEach(el => el.classList.toggle('on', el.dataset.i === String(i)));
  const current = () => [...views].find(v => !v.hidden);
  const stopCycle = () => { clearInterval(timer); timer = null; };
  views.forEach(view => view.querySelectorAll('[data-i]').forEach(el => {
    el.addEventListener('click', () => { stopCycle(); select(view, el.dataset.i); });
    el.addEventListener('mouseenter', () => { if (!timer) select(view, el.dataset.i); });
  }));
  document.querySelectorAll('.seg button').forEach(tab => tab.addEventListener('click', () => {
    document.querySelectorAll('.seg button').forEach(t => t.setAttribute('aria-selected', t === tab));
    views.forEach(v => v.hidden = v.id !== tab.dataset.view);
    select(current(), 1);
  }));
  select(current(), 1);
  if (!still) {
    let i = 1;
    timer = setInterval(() => { i = i % 4 + 1; select(current(), i); }, 3500);
  }
}

// ---------- Rackside front panel: demo port states, read on hover, focus or tap ----------
const chassis = document.querySelector('.chassis');
if (chassis) {
  const words = JSON.parse(chassis.dataset.words);
  const ports = [...chassis.querySelectorAll('.port')];
  const name = chassis.querySelector('.readout b'), text = chassis.querySelector('.readout span');
  const show = p => {
    ports.forEach(q => q.classList.remove('sel')); p.classList.add('sel');
    const [title, body] = words[p.dataset.s];
    name.textContent = p.getAttribute('aria-label');
    text.innerHTML = `<em>${title}.</em> ${body}` + (p.dataset.fiber && p.dataset.s !== 'off' ? ' ' + words.fiber[1] : '');
  };
  ports.forEach(p => {
    ['pointerenter', 'focus', 'click'].forEach(ev => p.addEventListener(ev, () => show(p)));
    const l = p.querySelector('.l'), s = p.dataset.s;
    if (s === 'err') l.classList.add('r'); else if (s !== 'off') l.classList.add('g');
  });
  show(ports[0]);
  const tick = () => ports.forEach(p => {
    const a = p.querySelector('.a'), l = p.querySelector('.l'), s = p.dataset.s;
    if (s === 'busy') a.classList.toggle('g', Math.random() < .55);
    if (s === 'link') a.classList.toggle('g', Math.random() < .06);
    if (s === 'err') a.classList.toggle('r', Math.random() < .4);
    if (s === 'flap') l.classList.toggle('y', Math.random() < .5);
  });
  if (still) { ports.forEach(p => { if (p.dataset.s === 'busy') p.querySelector('.a').classList.add('g'); if (p.dataset.s === 'flap') p.querySelector('.l').classList.add('y'); }); }
  else setInterval(tick, 130);
  once(chassis, c => c.classList.add('seen'), .3);
}

// ---------- Black cats peeking over Contact us and Support: eyes follow the pointer, a wave, a puzzled tilt, and now and then they duck and pop back up ----------
const peeks = [...document.querySelectorAll('.peek')];
if (peeks.length) {
  let seen = false;
  addEventListener('pointermove', e => {
    peeks.forEach(pk => {
      const b = pk.getBoundingClientRect(), ex = b.left + b.width / 2, ey = b.top + b.height * .56;
      const a = Math.atan2(e.clientY - ey, e.clientX - ex), d = Math.min(1, Math.hypot(e.clientX - ex, e.clientY - ey) / 140);
      pk.querySelectorAll('.pup').forEach(p => p.setAttribute('transform', `translate(${(Math.cos(a) * 3.6 * d).toFixed(2)} ${(Math.sin(a) * 3.2 * d).toFixed(2)})`));
    });
  }, { passive: true });
  peeks.forEach((pk, i) => {
    const btn = pk.closest('a'), mood = i === 0 ? 'wave' : 'ask';
    ['pointerenter', 'focus'].forEach(ev => btn.addEventListener(ev, () => { pk.classList.remove('duck'); pk.classList.add(mood); }));
    ['pointerleave', 'blur'].forEach(ev => btn.addEventListener(ev, () => pk.classList.remove(mood)));
  });
  const moods = { duck: 1700, 'twitch-l': 800, 'twitch-r': 800, flick: 1100, slow: 1300 };
  // In the winter look their breath shows in the cold now and then.
  if (document.documentElement.classList.contains('winter')) moods.puff = 1900;
  const names = Object.keys(moods);
  function idle() {
    if (seen) {
      const pk = peeks[Math.floor(Math.random() * peeks.length)], m = names[Math.floor(Math.random() * names.length)];
      if (!pk.classList.contains('wave') && !pk.classList.contains('ask')) { pk.classList.add(m); setTimeout(() => pk.classList.remove(m), moods[m]); }
    }
    setTimeout(idle, 2600 + Math.random() * 3400);
  }
  new IntersectionObserver(es => es.forEach(e => seen = e.isIntersecting)).observe(peeks[0]);
  if (!still) setTimeout(idle, 1500);
}
