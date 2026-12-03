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
  let w = 0, h = 0, cols = 0, rows = 0, packets = [], words = [], mx = -999, my = -999, last = 0, time = 0, visible = true;
  function size() {
    const dpr = Math.min(2, devicePixelRatio || 1);
    w = cv.clientWidth; h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    cols = Math.ceil(w / G) + 1; rows = Math.ceil(h / G) + 1;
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
    while (packets.filter(p => !p.gone).length < Math.max(7, Math.round(w / 90))) spawn(false);
    words = words.filter(o => time - o.t < o.life);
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
  }
  function frame(ts) {
    const dt = Math.min(.05, (ts - last) / 1000 || 0); last = ts;
    if (visible) { step(dt); draw(); }
    requestAnimationFrame(frame);
  }
  size();
  for (let i = 0; i < Math.max(7, Math.round(w / 90)); i++) spawn(true);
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
