{
  const R = WCRig, TAU = Math.PI * 2;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const now = () => performance.now();
  const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('weird-cursor-v2') || '{}'); } catch {}
  const st = { skin: saved.skin || 'beanie', sound: saved.sound !== false, vol: saved.vol ?? 0.7 };
  const save = () => { try { localStorage.setItem('weird-cursor-v2', JSON.stringify(st)); } catch {} };

  // ---------- shared helpers ----------
  const PADDIRS = [['↖', -1, -1], ['↑', 0, -1], ['↗', 1, -1], ['←', -1, 0], ['', 0, 0], ['→', 1, 0], ['↙', -1, 1], ['↓', 0, 1], ['↘', 1, 1]];
  const yawOf = (dx, dy) => R.yawFor(dx, dy);
  function pad(el, cur, onPick) {
    el.innerHTML = PADDIRS.map(([a, x, y], i) => a ? `<button data-i="${i}" aria-label="Face ${a}" aria-pressed="${i === cur}">${a}</button>` : '<button class="c" tabindex="-1" aria-hidden="true"></button>').join('');
    el.addEventListener('click', e => {
      const b = e.target.closest('button[data-i]'); if (!b) return;
      el.querySelectorAll('button[data-i]').forEach(x => x.setAttribute('aria-pressed', x === b));
      const [, x, y] = PADDIRS[+b.dataset.i]; onPick(yawOf(x, y), +b.dataset.i);
    });
  }
  const small = R.renderer();
  function thumb(canvas, clip, t, dir, skin) {
    const p = R.sample(clip, t);
    const { canvas: c } = small.draw(p, skin || st.skin, dir);
    const g = canvas.getContext('2d'); g.imageSmoothingEnabled = false;
    g.clearRect(0, 0, canvas.width, canvas.height); const kk = c._k || 1; g.imageSmoothingEnabled = kk > 1; g.drawImage(c, 20 * kk, 26 * kk, 72 * kk, 67 * kk, 0, 0, canvas.width, canvas.height);
  }

  // cat picker
  const SK = ['beanie', 'rusty', 'glitch'];   // launch cats (GPT art); lucky, tux, stereo, hypno come later
  if (!SK.includes(st.skin)) st.skin = 'beanie';
  const nextSkin = () => SK[(SK.indexOf(st.skin) + 1) % SK.length];
  $('cats').innerHTML = SK.map(s => `<button data-s="${s}" aria-label="${R.SKINS[s].name}" title="${R.SKINS[s].name}" aria-pressed="${s === st.skin}"><canvas width="112" height="104"></canvas></button>`).join('');
  $('cats').querySelectorAll('button').forEach(b => thumb(b.querySelector('canvas'), 'sit', 0.7, 0.5, b.dataset.s));
  $('cats').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSkin(b.dataset.s); });
  function setSkin(s) {
    if (s === st.skin) return;
    st.skin = s; save();
    $('cats').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === s));
    drawMoves(); sheetDirty = true; if (view === 'sheet') drawSheet(); drawGet(); dispatchEvent(new Event('wcskin'));
    if (game) game.poof();
  }

  // ---------- sound ----------
  let ac = null;
  function audio() { if (!st.sound) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); } catch { ac = null; } return ac; }
  function meowSound(pitch = 1, loud = st.vol) {
    const a = audio(); if (!a || loud <= 0) return;
    const t = a.currentTime;
    const osc = a.createOscillator(), vib = a.createOscillator(), vg = a.createGain(), f1 = a.createBiquadFilter(), f2 = a.createBiquadFilter(), gn = a.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(420 * pitch, t); osc.frequency.exponentialRampToValueAtTime(800 * pitch, t + 0.14); osc.frequency.exponentialRampToValueAtTime(470 * pitch, t + 0.5);
    vib.frequency.value = 7; vg.gain.value = 9 * pitch; vib.connect(vg).connect(osc.frequency);
    f1.type = 'bandpass'; f1.Q.value = 3; f1.frequency.setValueAtTime(700, t); f1.frequency.linearRampToValueAtTime(1500, t + 0.16); f1.frequency.linearRampToValueAtTime(900, t + 0.5);
    f2.type = 'lowpass'; f2.frequency.value = 3200;
    gn.gain.setValueAtTime(0.0001, t); gn.gain.exponentialRampToValueAtTime(0.45 * loud + 0.001, t + 0.04); gn.gain.setValueAtTime(0.4 * loud + 0.001, t + 0.32); gn.gain.exponentialRampToValueAtTime(0.0001, t + 0.56);
    osc.connect(f1).connect(f2).connect(gn).connect(a.destination);
    osc.start(t); vib.start(t); osc.stop(t + 0.6); vib.stop(t + 0.6);
  }
  function blip(f = 660, d = 0.08, type = 'square', vol = 0.06) {
    const a = audio(); if (!a) return;
    const t = a.currentTime, os = a.createOscillator(), gn = a.createGain();
    os.type = type; os.frequency.setValueAtTime(f, t); os.frequency.exponentialRampToValueAtTime(f * 1.5, t + d);
    gn.gain.setValueAtTime(vol * (0.3 + st.vol), t); gn.gain.exponentialRampToValueAtTime(0.0001, t + d);
    os.connect(gn).connect(a.destination); os.start(t); os.stop(t + d + 0.02);
  }
  function purr(len = 1.6) {
    const a = audio(); if (!a) return;
    const t = a.currentTime, buf = a.createBuffer(1, a.sampleRate * len, a.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) { const s = i / a.sampleRate; d[i] = (Math.random() * 2 - 1) * (0.5 + 0.5 * Math.sin(s * TAU * 24)) * Math.min(1, s * 6, (len - s) * 4); }
    const src = a.createBufferSource(), lp = a.createBiquadFilter(), gn = a.createGain();
    src.buffer = buf; lp.type = 'lowpass'; lp.frequency.value = 220; gn.gain.value = 0.6 * st.vol;
    src.connect(lp).connect(gn).connect(a.destination); src.start(t);
  }
  $('sound').setAttribute('aria-pressed', st.sound); $('sound').textContent = st.sound ? 'Sound on' : 'Sound off';
  $('sound').addEventListener('click', () => { st.sound = !st.sound; save(); $('sound').setAttribute('aria-pressed', st.sound); $('sound').textContent = st.sound ? 'Sound on' : 'Sound off'; if (st.sound) audio(); });

  // ---------- get it ----------
  const BASE = 'https://weirdcats.xyz/cursor/';
  function drawGet() {
    const s = st.skin, N = R.SKINS[s].name;
    $('dlwin').href = 'cursors/weird-cursor-' + s + '-windows.zip';
    $('dlmac').href = 'cursors/weird-cursor-' + s + '.cape';
    $('get').querySelectorAll('.cn').forEach(e => e.textContent = 'Weird Cursor ' + N);
    $('snip').textContent = `<script src="${BASE}weird-cursor.js" data-cat="${s}" defer></` + 'script>';
    $('prevs').innerHTML = SK.map(k => `<img src="cursors/preview-${k}.png" alt="${R.SKINS[k].name} cursor" title="${R.SKINS[k].name}">`).join('');
  }
  $('copy').addEventListener('click', () => { navigator.clipboard?.writeText($('snip').textContent); $('copy').textContent = 'Copied'; setTimeout(() => $('copy').textContent = 'Copy', 1200); });

  // ---------- views ----------
  let view = 'play';
  function route() {
    const h = location.hash.slice(1);
    view = h === 'sheet' || h === 'mechanism' || h === 'get' ? h : 'play';
    if (view === 'get') drawGet();
    document.querySelectorAll('section').forEach(s => s.classList.toggle('on', s.id === view));
    document.querySelectorAll('.tabs a').forEach(a => a.toggleAttribute('aria-current', a.getAttribute('href') === '#' + view));
    $('cv').style.display = view === 'play' ? '' : 'none';
    if (view === 'sheet' && sheetDirty) drawSheet();
  }
  addEventListener('hashchange', route);

  // ---------- playground ----------
  const cv = $('cv'), g = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1;
  let SC = 3;
  function fit() { SC = innerWidth < 600 ? 1.3 : 2; dpr = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
  fit(); addEventListener('resize', fit);
  const rr = R.renderer();

  const MOVES = [
    ['move', 'Move', 'walk', 0.3], ['left', 'Left click', 'leftPaw', 0.35], ['right', 'Right click', 'rightPaw', 0.35], ['middle', 'Middle click', 'bothPaws', 0.4],
    ['yarn', 'Drag yarn', 'run', 0.1], ['load', 'Load', 'loading', 0.3], ['scroll', 'Scroll', 'roll', 0.2], ['volume', 'Volume', 'meow', 0.45],
    ['gentle', 'Shake gently', 'purrTurn', 0.5], ['hard', 'Shake hard', 'spinFall', 1.7], ['rest', 'Rest', 'sleep', 0.5], ['sig', 'Signature move', 'SIG', 0.5], ['switch', 'Switch cat', 'sit', 0.7],
  ];
  function drawMoves() {
    $('moves').innerHTML = MOVES.map(([k, t]) => `<button data-k="${k}"><canvas width="112" height="104"></canvas><span>${t}</span></button>`).join('');
    $('moves').querySelectorAll('button').forEach((b, i) => { const m = MOVES[i]; thumb(b.querySelector('canvas'), m[2] === 'SIG' ? R.SIG[st.skin] : m[2], m[3], 0.6, m[0] === 'switch' ? nextSkin() : st.skin); });
  }
  drawMoves();
  addEventListener('wcsheets', () => { $('cats').querySelectorAll('button').forEach(b => thumb(b.querySelector('canvas'), 'sit', 0.7, 0.5, b.dataset.s)); drawMoves(); try { drawSheet(); } catch (e) {} });
  function flash(k) { const b = $('moves').querySelector(`[data-k="${k}"]`); if (!b) return; b.classList.add('on'); clearTimeout(b._t); b._t = setTimeout(() => b.classList.remove('on'), 800); }

  const P = { x: 0, y: 0, seen: false, touch: false, last: now() };
  const yarn = { x: 0, y: 0, vx: 0, vy: 0, held: false, ang: 0, touched: -1e9 };
  const parts = [];

  const game = (() => {
    const c = { x: 0, y: 0, yaw: R.yawFor(-1, 1), clip: 'idle', t: 0, act: null, then: null, until: 0, from: null, blend: 1, idle: 0, pose: R.rest(), sleeping: false, napAt: null, swat: 0 };
    function setClip(name, t = 0) {
      if (c.clip === name) return;
      c.from = c.pose; c.blend = 0; c.clip = name; c.t = t;
    }
    function play(name, opt = {}) {
      setClip(name); c.clip = name; c.t = 0; c.act = name; c.then = opt.then || null; c.until = opt.ms ? now() + opt.ms : 0; c.idle = 0;
      if (name !== 'sleep' && name !== 'lieDown') { c.sleeping = false; c.napAt = null; }
    }
    function busy() {
      if (!c.act) return false;
      const C = R.C[c.act];
      if (c.until) return now() < c.until;
      return c.t < C.dur;
    }
    function wakeIfNeeded() {
      if (c.sleeping || c.clip === 'sleep' || c.clip === 'lieDown') { c.sleeping = false; play('wakeUp'); return true; }
      return false;
    }
    return {
      c, play, busy,
      poof() { burst(c.x, c.y - 40, 16, 'poof'); blip(440, 0.12, 'triangle', 0.08); },
      paw(which) { if (wakeIfNeeded()) return; play(which === 'l' ? 'leftPaw' : which === 'r' ? 'rightPaw' : 'bothPaws'); setTimeout(() => blip(which === 'b' ? 200 : 300, 0.08, 'square', 0.07), 330); flash(which === 'l' ? 'left' : which === 'r' ? 'right' : 'middle'); },
      meow() { if (wakeIfNeeded()) return; play('meow'); setTimeout(() => meowSound(0.95 + Math.random() * 0.2), 120); flash('volume'); },
      load() { c.loadUntil = now() + 2600; flash('load'); },
      roll() { if (c.act !== 'roll') play('roll', { ms: 380 }); else c.until = now() + 380; flash('scroll'); },
      gentle() { play('purrTurn'); purr(); flash('gentle'); },
      hard() { play('spinFall'); blip(160, 0.3, 'sawtooth', 0.07); setTimeout(() => { meowSound(1.35); blip(110, 0.1, 'square', 0.08); burst(c.x, c.y, 8, 'dust'); }, 1050); flash('hard'); },
      rest() { play('lieDown', { then: 'sleep' }); c.napAt = { x: P.x, y: P.y }; c.sleeping = true; flash('rest'); },
      stretch() { play('stretch'); },
      sig() { if (wakeIfNeeded()) return; play(R.SIG[st.skin]); flash('sig'); if (st.skin === 'stereo') blip(523, 0.1, 'square', 0.05); },
    };
  })();
  const c = game.c; window.__cat = c; window.__game = game;

  function burst(x, y, n, kind) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * TAU, sp = 0.05 + Math.random() * 0.16;
      parts.push({ kind, x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 0.06, t0: now(), life: 500 + Math.random() * 400 });
    }
  }

  // input
  if (matchMedia('(pointer: coarse)').matches) $('hint').innerHTML = '<b>Touch the screen</b>Drag your finger and the cat follows. Tap to make it swat, drag the yarn, or leave it alone.';
  const isUI = el => el && el.closest && el.closest('header,#moves,.file,.menu,.win,button,a,input');
  let flips = [], lastSign = 0, peak = 0, downAt = null, lastMoveT = now();
  addEventListener('pointermove', e => {
    if (view !== 'play') return;
    const t = now(), dt = Math.max(1, t - lastMoveT), vx = (e.clientX - P.x) / dt;
    P.touch = e.pointerType === 'touch';
    P.x = e.clientX; P.y = e.clientY; lastMoveT = t;
    if (!P.seen) { P.seen = true; c.x = P.x - 36; c.y = P.y + 52; $('hint').style.opacity = 0; }
    if (c.napAt && Math.hypot(P.x - c.napAt.x, P.y - c.napAt.y) > 90) c.napAt = null;
    if (!c.napAt) P.last = t;
    if (yarn.held) { yarn.vx = (P.x - yarn.x) / dt; yarn.vy = (P.y - yarn.y) / dt; yarn.x = P.x; yarn.y = P.y; yarn.ang += yarn.vx * dt * 0.05; yarn.touched = t; }
    if (!downAt && Math.abs(vx) > 1.1) {
      const s = Math.sign(vx); peak = Math.max(peak, Math.abs(vx));
      if (lastSign && s !== lastSign) flips.push(t);
      lastSign = s;
    }
    flips = flips.filter(f => t - f < 900);
    if (flips.length >= 5 && peak > 3) { flips = []; peak = 0; if (c.act !== 'spinFall') game.hard(); }
    else if (flips.length >= 3 && peak <= 3 && !game.busy()) { flips = []; game.gentle(); }
    if (t - (flips[flips.length - 1] || 0) > 900) peak = 0;
  }, { passive: true });
  addEventListener('pointerdown', e => {
    if (view !== 'play') return;
    audio();
    P.x = e.clientX; P.y = e.clientY; P.touch = e.pointerType === 'touch';
    if (!P.seen) { P.seen = true; c.x = P.x; c.y = P.y + 8; $('hint').style.opacity = 0; }
    if (!e.target.closest('.menu')) closeMenu();
    if (isUI(e.target)) return;
    if (e.button === 0 && Math.hypot(P.x - yarn.x, P.y - yarn.y) < (P.touch ? 44 : 26)) { yarn.held = true; yarn.touched = now(); flash('yarn'); return; }
    downAt = { x: P.x, y: P.y };
    if (e.button === 1) { e.preventDefault(); game.paw('b'); if (Math.hypot(P.x - yarn.x, P.y - yarn.y) < 60) { const a = Math.atan2(yarn.y - c.y, yarn.x - c.x); setTimeout(() => { yarn.vx = Math.cos(a) * 1.6; yarn.vy = Math.sin(a) * 1.6; yarn.touched = now(); }, 300); } }
  });
  addEventListener('pointerup', e => {
    if (view !== 'play') return;
    if (yarn.held) { yarn.held = false; yarn.vx = clamp(yarn.vx, -1.2, 1.2); yarn.vy = clamp(yarn.vy, -1.2, 1.2); yarn.touched = now(); }
    else if (downAt && e.button === 0) game.paw('l');
    downAt = null;
  });
  addEventListener('contextmenu', e => {
    if (view !== 'play') return;
    e.preventDefault();
    const f = e.target.closest('.file');
    if (f) { selectFile(f); openMenu(e.clientX, e.clientY, f); }
    game.paw('r');
  });
  addEventListener('wheel', e => { if (view === 'play' && !e.target.closest('.win')) game.roll(); }, { passive: true });
  addEventListener('keydown', e => {
    if (view !== 'play' || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'Escape') { closeMenu(); return; }
    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); setVol(st.vol + (e.key === 'ArrowUp' ? 0.1 : -0.1)); game.meow(); }
    else if (e.key === 'm' || e.key === 'M') game.meow();
    else if (e.key === 's' || e.key === 'S') game.sig();
  });
  let volT;
  function setVol(v) {
    st.vol = clamp(Math.round(v * 10) / 10, 0, 1); save();
    $('vol').querySelector('i').style.height = st.vol * 100 + '%'; $('vol').classList.add('on');
    clearTimeout(volT); volT = setTimeout(() => $('vol').classList.remove('on'), 1400);
  }
  $('vol').querySelector('i').style.height = st.vol * 100 + '%';

  $('moves').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    audio();
    const k = b.dataset.k;
    if (k === 'move') { flash('move'); demoTarget = { x: W * (0.2 + Math.random() * 0.6), y: H * (0.3 + Math.random() * 0.3), until: now() + 2200 }; }
    else if (k === 'left') game.paw('l');
    else if (k === 'right') game.paw('r');
    else if (k === 'middle') game.paw('b');
    else if (k === 'yarn') { flash('yarn'); yarn.x = c.x - 40; yarn.y = c.y - 60; yarn.vx = (Math.random() < 0.5 ? -1 : 1) * 0.9; yarn.vy = (Math.random() - 0.5) * 0.6; yarn.touched = now(); }
    else if (k === 'load') game.load();
    else if (k === 'scroll') { game.play('roll', { ms: 1400 }); flash('scroll'); }
    else if (k === 'volume') { setVol(st.vol >= 1 ? 0.3 : st.vol + 0.3); game.meow(); }
    else if (k === 'gentle') game.gentle();
    else if (k === 'hard') game.hard();
    else if (k === 'rest') game.rest();
    else if (k === 'sig') game.sig();
    else if (k === 'switch') { setSkin(nextSkin()); flash('switch'); }
  });
  let demoTarget = null;

  // meow.txt desktop files
  let files = [{ name: 'meow.txt', x: 0, y: 0 }];
  const FILE_TEXT = 'To do:\n1. Nap\n2. Catch the yarn\n3. Nap again';
  function renderFiles() {
    document.querySelectorAll('.file').forEach(f => f.remove());
    files.forEach((f, i) => {
      const el = document.createElement('button');
      el.className = 'file'; el.dataset.i = i;
      el.style.right = (24 + (i % 2) * 96) + 'px'; el.style.top = (96 + Math.floor(i / 2) * 96) + 'px';
      el.innerHTML = `<i></i><span></span>`; el.querySelector('span').textContent = f.name;
      el.addEventListener('click', () => selectFile(el));
      el.addEventListener('dblclick', () => openWin(f.name, 'text'));
      $('play').append(el);
    });
  }
  function selectFile(el) { document.querySelectorAll('.file').forEach(f => f.classList.toggle('sel', f === el)); }
  let menuEl = null;
  function closeMenu() { if (menuEl) { menuEl.remove(); menuEl = null; } }
  function openMenu(x, y, fileEl) {
    closeMenu();
    const f = files[+fileEl.dataset.i];
    menuEl = document.createElement('div'); menuEl.className = 'menu';
    menuEl.innerHTML = '<button data-a="open">Open</button><button>Open With &#9656;</button><hr><button data-a="trash">Move to Trash</button><hr><button data-a="info">Get Info</button><button>Rename</button><button>Compress &ldquo;' + f.name + '&rdquo;</button><button data-a="dup">Duplicate</button><button>Make Alias</button><button>Quick Look</button><hr><button>Copy</button><button>Share&hellip;</button><hr><div class="tags"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#ffd422"></i><i style="background:#28c840"></i><i style="background:#3ee6ff"></i><i style="background:#8d8f96"></i></div><button>Tags&hellip;</button><hr><button>Quick Actions &#9656;</button><button>Services &#9656;</button>';
    document.body.append(menuEl);
    const r = menuEl.getBoundingClientRect();
    menuEl.style.left = Math.min(x, innerWidth - r.width - 8) + 'px'; menuEl.style.top = Math.min(y, innerHeight - r.height - 8) + 'px';
    menuEl.addEventListener('click', e => {
      const a = e.target.closest('button')?.dataset.a; if (!a) return;
      closeMenu();
      if (a === 'open') openWin(f.name, 'text');
      else if (a === 'info') openWin(f.name, 'info');
      else if (a === 'dup') { if (files.length < 6) { files.push({ name: f.name.replace(/\.txt$/, '') + ' copy.txt' }); renderFiles(); } game.meow(); }
      else if (a === 'trash') { files = files.filter(x => x !== f); if (!files.length) setTimeout(() => { files = [{ name: 'meow.txt' }]; renderFiles(); }, 2500); renderFiles(); game.paw('b'); }
    });
  }
  function openWin(name, kind) {
    document.querySelectorAll('.win').forEach(w => w.remove());
    const w = document.createElement('div'); w.className = 'win';
    w.innerHTML = `<div class="bar"><b></b><b></b><b></b><span></span></div>`;
    w.querySelector('span').textContent = kind === 'info' ? name + ' Info' : name;
    if (kind === 'info') {
      const dl = document.createElement('dl');
      [['Kind', 'Plain text'], ['Size', FILE_TEXT.length + ' bytes'], ['Where', 'Weird Cats · Desktop'], ['Created', new Date().toLocaleDateString()], ['Owner', R.SKINS[st.skin].name]].forEach(([k, v]) => { const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = k; dd.textContent = v; dl.append(dt, dd); });
      w.append(dl);
    } else { const pre = document.createElement('pre'); pre.textContent = FILE_TEXT; w.append(pre); }
    w.style.left = Math.max(12, W / 2 - 150) + 'px'; w.style.top = Math.max(90, H * 0.28) + 'px';
    w.querySelector('.bar b').addEventListener('click', () => w.remove());
    $('play').append(w);
  }
  renderFiles();

  // ---------- loop ----------
  let last = now();
  function step() {
    const t = now(), dt = Math.min(40, t - last); last = t;
    if (view === 'play') { update(t, dt); draw(t, dt); }
    else if (view === 'mechanism') mechFrame(dt);
    requestAnimationFrame(step);
  }

  function update(t, dt) {
    // yarn physics
    if (!yarn.held) {
      const r = 12, floor = floorY();
      yarn.x += yarn.vx * dt; yarn.y += yarn.vy * dt;
      const fr = Math.pow(0.994, dt); yarn.vx *= fr; yarn.vy *= fr;
      if (yarn.y > floor) { yarn.y = floor; yarn.vy = -Math.abs(yarn.vy) * 0.6; }
      if (yarn.y < r + 60) { yarn.y = r + 60; yarn.vy = Math.abs(yarn.vy) * 0.6; }
      if (yarn.x < r) { yarn.x = r; yarn.vx = Math.abs(yarn.vx) * 0.7; }
      if (yarn.x > W - r) { yarn.x = W - r; yarn.vx = -Math.abs(yarn.vx) * 0.7; }
      yarn.ang += yarn.vx * dt * 0.05;
    }
    if (!yarn.placed) { const f = floorY(); if (f > 200) { yarn.placed = true; placeYarn(); } }
    const yarnLive = yarn.held || t - yarn.touched < 6000;

    // target
    let T = null;
    if (demoTarget && t < demoTarget.until) T = demoTarget;
    else if (yarnLive) T = { x: yarn.x + (yarn.x < c.x ? 26 : -26), y: yarn.y + 12 };
    else if (P.seen) {
      // the mouse pointer leads, the cat follows and stops beside it (on the side it came from)
      if (P.touch) T = { x: P.x, y: P.y - 10 };
      else { const sd = c.x < P.x - 4 ? -1 : c.x > P.x + 4 ? 1 : (c.side || -1); c.side = sd; T = { x: P.x + sd * 36, y: P.y + 52 }; }
    }

    c.t += dt / 1000;
    if (c.act && !game.busy()) {
      const next = c.then; c.act = null; c.then = null;
      if (next === 'sleep') { c.sleeping = true; game.play('sleep', { ms: 1e9 }); flash('rest'); }
      else if (next) game.play(next);
    }
    if (c.act) {
      // actions hold the cat in place (roll keeps rolling)
    } else {
      const dx = T ? T.x - c.x : 0, dy = T ? T.y - c.y : 0, d = Math.hypot(dx, dy);
      if (T && d > 10 && !c.napAt) {
        const run = d > 150 || (yarnLive && !yarn.held && d > 60);
        const sp = (run ? 0.42 : 0.15) * Math.min(1, d / 40);
        const mv = Math.min(d, sp * dt);
        c.x += dx / d * mv; c.y += dy / d * mv;
        const want = R.yawFor(dx, dy);
        const diff = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw));
        c.yaw += clamp(diff, -0.012 * dt, 0.012 * dt);
        const clip = run ? 'run' : 'walk';
        if (c.clip !== clip) { const keep = c.t; c.from = c.pose; c.blend = 0; c.clip = clip; c.t = keep; }
        c.t += mv / (run ? 52 : 34) * R.C[clip].dur - dt / 1000;
        c.idle = 0; flash('move');
      } else {
        c.idle += dt;
        if (c.idle > 900) { const front = R.yawFor(Math.sin(c.yaw) >= 0 ? 1 : -1, 1), df = Math.atan2(Math.sin(front - c.yaw), Math.cos(front - c.yaw)); if (Math.cos(df) < 0.75) c.yaw += clamp(df, -0.004 * dt, 0.004 * dt); }
        let want = 'idle';
        if (c.idle > 6000) want = 'sit';
        if (c.idle > 22000 || c.napAt) { game.play('lieDown', { then: 'sleep' }); c.sleeping = true; }
        else if (c.clip !== want) { c.from = c.pose; c.blend = 0; c.clip = want; c.t = 0; }
        // swat the yarn when close
        if (yarnLive && !yarn.held && Math.hypot(yarn.x - c.x, yarn.y + 12 - c.y) < 50 && Math.hypot(yarn.vx, yarn.vy) < 0.05 && t - c.swat > 900) {
          c.swat = t;
          c.yaw = R.yawFor(yarn.x - c.x, yarn.y + 12 - c.y);
          game.paw(Math.random() < 0.5 ? 'l' : 'r');
          setTimeout(() => { yarn.vx = Math.sin(c.yaw) * (0.5 + Math.random() * 0.4) + (Math.random() - 0.5) * 0.3; yarn.vy = Math.cos(c.yaw) * 0.3 + (Math.random() - 0.5) * 0.3; }, 330);
        }
      }
    }
    // pose with crossfade
    let p = R.sample(c.clip, c.t);
    if (c.clip === 'sleep' || (c.act && R.C[c.act] && !R.C[c.act].loop && c.t > R.C[c.act].dur && R.C[c.act].hold)) p = R.sample(c.clip, c.clip === 'sleep' ? c.t : R.C[c.clip].dur);
    if (c.blend < 1 && c.from) { c.blend = Math.min(1, c.blend + dt / 200); p = R.mix(c.from, p, ease(c.blend)); }
    p.fx.t = p.fx.t || c.t;
    p.fx.loud = st.vol;
    if (c.loadUntil && t < c.loadUntil) { p.fx.spinner = 1; p.fx.t = t / 1000; }
    c.pose = p;
  }

  const SPR = { x: 0, y: 0 };
  function draw(t, dt) {
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    g.imageSmoothingEnabled = false;
    // yarn
    drawYarn();
    if (P.seen) {
      const { canvas } = rr.draw(c.pose, st.skin, c.yaw);
      const x = Math.round(c.x - R.GX * SC), y = Math.round(c.y - R.GY * SC);
      g.imageSmoothingEnabled = !!canvas._k; g.imageSmoothingQuality = 'high';
      g.drawImage(canvas, x, y, R.PW * SC, R.PH * SC);
      g.imageSmoothingEnabled = false;
      SPR.x = x; SPR.y = y;
    }
    // particles
    for (let i = parts.length - 1; i >= 0; i--) {
      const p = parts[i], e = t - p.t0;
      if (e > p.life) { parts.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 0.0002 * dt;
      g.globalAlpha = 1 - e / p.life; g.fillStyle = p.kind === 'poof' ? '#8d8f96' : '#b9b9b4';
      const z = p.kind === 'poof' ? 8 : 4; g.fillRect(Math.round(p.x), Math.round(p.y), z, z);
    }
    g.globalAlpha = 1;
  }
  const ARROW = ['1.........', '11........', '121.......', '1221......', '12221.....', '122221....', '1222221...', '12222221..', '122211111.', '1211221...', '11.1221...', '....11....'];
  function arrow(x, y) {
    for (let r = 0; r < ARROW.length; r++) for (let k = 0; k < ARROW[r].length; k++) {
      const v = ARROW[r][k]; if (v === '.') continue;
      g.fillStyle = v === '1' ? '#0c0d0f' : '#f4f4f0'; g.fillRect(x + k * 2, y + r * 2, 2, 2);
    }
  }
  function drawYarn() {
    const r = 12;
    g.save(); g.translate(Math.round(yarn.x), Math.round(yarn.y));
    // loose thread
    g.fillStyle = '#ffd422';
    for (let i = 0; i < 14; i++) g.fillRect(Math.round(-r - i * 2.2), Math.round(r - 2 + Math.sin(i * 0.8 + yarn.ang) * 2), 2, 2);
    g.rotate(yarn.ang);
    for (let y = -r; y < r; y += 3) for (let x = -r; x < r; x += 3) {
      const d = Math.hypot(x + 1.5, y + 1.5); if (d > r) continue;
      const band = Math.floor((x * 0.7 + y * 0.7 + 40) / 5) % 2;
      g.fillStyle = d > r - 3 ? '#0c0d0f' : band ? '#ffd422' : '#e0a812';
      g.fillRect(x, y, 3, 3);
    }
    g.restore();
  }
  function floorY() { return Math.min(H - 20, $('moves').getBoundingClientRect().top - 16); }
  function placeYarn() { yarn.x = W * 0.22; yarn.y = floorY(); }
  placeYarn();

  // ---------- sprite sheet ----------
  let sheetDir = 0, sheetDirty = true, allDirs = false;
  pad($('spad'), 6, (yaw) => { sheetDir = yaw; drawSheet(); });
  sheetDir = R.yawFor(-1, 1);
  $('alldirs').addEventListener('click', () => { allDirs = !allDirs; $('alldirs').setAttribute('aria-pressed', allDirs); drawSheet(); });
  const FPS = 10;
  function framesOf(clip) { return R.hasSheet && R.hasSheet(st.skin) ? 8 : R.C[clip].frames; }
  let sheetClip = null, sheetTimer = null;
  function cellCanvas(clip, frames, yaw, S) {
    const CX = 12, CY = 6, CW2 = 88, CH2 = 92, C = R.C[clip];
    const cvs = document.createElement('canvas'); cvs.width = frames.length * CW2 * S; cvs.height = CH2 * S;
    const gg = cvs.getContext('2d'); gg.imageSmoothingEnabled = false;
    frames.forEach((i, k) => {
      const nf = framesOf(clip), tt = C.loop ? C.dur * i / nf : C.dur * (i + 0.5) / nf;
      const { canvas } = small.draw(R.sample(clip, tt), st.skin, yaw);
      const kk = canvas._k || 1; gg.imageSmoothingEnabled = kk > 1; gg.drawImage(canvas, CX * kk, CY * kk, CW2 * kk, CH2 * kk, k * CW2 * S, 0, CW2 * S, CH2 * S);
    });
    cvs.dataset.n = frames.length; return cvs;
  }
  function drawSheet() {
    sheetDirty = false; clearInterval(sheetTimer);
    const wrap = $('sheetwrap'); wrap.innerHTML = '';
    if (!sheetClip) {
      // overview: 2 columns, 4 sample frames per clip, the playing frame gets the yellow marker
      wrap.className = 'grid2';
      for (const clip of [...R.CLIPS, R.SIG[st.skin]]) {
        const n = framesOf(clip), pick = [0, 1, 2, 3].map(k => Math.floor(k * n / 4));
        const card = document.createElement('button'); card.className = 'card'; card.dataset.c = clip;
        card.innerHTML = `<h3>${R.LABEL[clip]}<small>${n} frames</small></h3>`;
        const row = document.createElement('div'); row.className = 'strip';
        const cv = cellCanvas(clip, pick, sheetDir, 1); row.append(cv);
        const mk = document.createElement('b'); mk.className = 'mark'; row.append(mk);
        card.append(row); wrap.append(card);
      }
      let k = 0;
      sheetTimer = setInterval(() => { k = (k + 1) % 4; wrap.querySelectorAll('.mark').forEach(m => m.style.left = (k * 25) + '%'); }, 350);
    } else {
      wrap.className = 'detail';
      const clip = sheetClip, n = framesOf(clip);
      const top = document.createElement('div'); top.className = 'dhead';
      top.innerHTML = `<button class="chip" id="backall">&larr; All animations</button><h3>${R.LABEL[clip]}<small>${n} frames &middot; ${R.C[clip].loop ? 'loop' : 'one-shot'}</small></h3>`;
      wrap.append(top);
      const dirs = allDirs ? R.DIRS.map(d => d[1]) : [sheetDir];
      for (const yaw of dirs) {
        const g4 = document.createElement('div'); g4.className = 'grid4';
        for (let i = 0; i < n; i++) { const cell = document.createElement('div'); cell.append(cellCanvas(clip, [i], yaw, allDirs ? 1 : 2)); cell.insertAdjacentHTML('beforeend', `<span>${i + 1}</span>`); g4.append(cell); }
        wrap.append(g4);
      }
      let k = 0; const cells = () => wrap.querySelectorAll('.grid4 > div');
      sheetTimer = setInterval(() => { const cs = cells(); cs.forEach(c => c.classList.remove('on')); for (let d = 0; d < dirs.length; d++) cs[d * n + k]?.classList.add('on'); k = (k + 1) % n; }, R.C[clip].dur / n * 1000);
      $('backall').onclick = () => { sheetClip = null; drawSheet(); };
    }
  }
  $('sheetwrap').addEventListener('click', e => { const b = e.target.closest('.card'); if (b) { sheetClip = b.dataset.c; drawSheet(); scrollTo(0, 0); } });

  // ---------- mechanism ----------
  const M = { clip: 'walk', dir: R.yawFor(-1, 1), t: 0, play: true, speed: 1, bones: false };
  const stage = $('stage'), sg = stage.getContext('2d');
  const big = R.renderer();
  const chips = () => $('clips').innerHTML = [...R.CLIPS, R.SIG[st.skin]].map(k => `<button class="chip" data-c="${k}" aria-pressed="${k === M.clip}">${R.LABEL[k]}</button>`).join('');
  chips(); addEventListener('wcskin', chips);
  $('clips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; M.clip = b.dataset.c; M.t = 0; $('clips').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); });
  pad($('mpad'), 6, yaw => { M.dir = yaw; });
  $('pp').addEventListener('click', () => { M.play = !M.play; $('pp').textContent = M.play ? 'Pause' : 'Play'; });
  const stepF = k => { M.play = false; $('pp').textContent = 'Play'; const C = R.C[M.clip], fd = C.dur / framesOf(M.clip); M.t = clamp(Math.round(M.t / fd) * fd + k * fd, 0, C.dur - 1e-6); if (C.loop) M.t = (M.t + C.dur) % C.dur; };
  $('prev').addEventListener('click', () => stepF(-1)); $('next').addEventListener('click', () => stepF(1));
  $('speeds').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.id === 'bones') { M.bones = !M.bones; b.setAttribute('aria-pressed', M.bones); return; }
    M.speed = +b.dataset.s; $('speeds').querySelectorAll('[data-s]').forEach(x => x.setAttribute('aria-pressed', x === b));
  });
  $('scrub').addEventListener('input', e => { M.play = false; $('pp').textContent = 'Play'; M.t = R.C[M.clip].dur * e.target.value / 1000; });
  function mechFrame(dt) {
    const C = R.C[M.clip];
    if (M.play) { M.t += dt / 1000 * M.speed; if (M.t > C.dur) M.t = C.loop ? M.t % C.dur : (M.t > C.dur + 0.8 ? 0 : M.t); }
    const tt = Math.min(M.t, C.dur);
    const { canvas, model } = big.draw(R.sample(M.clip, tt), st.skin, M.dir);
    const k = stage.width / R.PW;
    sg.imageSmoothingEnabled = !!canvas._k; sg.clearRect(0, 0, stage.width, stage.height);
    sg.drawImage(canvas, 0, 0, stage.width, stage.height);
    if (M.bones) {
      sg.lineWidth = 3;
      model.bones.forEach(([a, b], i) => {
        sg.strokeStyle = i === 0 ? '#ff3fa4' : i <= 8 ? '#3ee6ff' : i <= 18 ? '#ffe14a' : '#ff3fa4';
        sg.beginPath(); sg.moveTo((R.GX + a.x) * k, (R.GY + a.y) * k); sg.lineTo((R.GX + b.x) * k, (R.GY + b.y) * k); sg.stroke();
        sg.fillStyle = '#f4f4f0'; sg.fillRect((R.GX + a.x) * k - 3, (R.GY + a.y) * k - 3, 6, 6); sg.fillRect((R.GX + b.x) * k - 3, (R.GY + b.y) * k - 3, 6, 6);
      });
    }
    const n = framesOf(M.clip);
    $('fr').textContent = `Frame ${Math.min(n, Math.floor(tt / R.C[M.clip].dur * n) + 1)} of ${n}`;
    if (M.play) $('scrub').value = Math.round(tt / C.dur * 1000);
  }

  route();
  if (!reduce) game.load();
  requestAnimationFrame(step);
}
