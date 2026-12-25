/* Weird Cursor: a Weird Cat that lives on your mouse pointer.
   Uses the Weird Cats Codex Pet v2 atlases (8 x 11 cells), here at half size (96 x 104 per cell).
   WeirdCursor.create({ base: 'sprites/', cats: [...], cat: 'beanie', size: 1, sound: true }) */
(() => {
  const CW = 96, CH = 104;
  const now = () => performance.now();
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  // pixel arrow, 1 = outline, 2 = fill, 3 = paw pad
  const ARROW = [
    '1..........',
    '11.........',
    '121........',
    '1221.......',
    '12221......',
    '122221.....',
    '1222221....',
    '12222221...',
    '122222221..',
    '1222211111.',
    '12212221...',
    '1211.1221..',
    '11...1221..',
    '......11...',
  ];

  function create(opt) {
    const o = Object.assign({ base: 'sprites/', cat: 'beanie', size: 1, sound: true, contextMenu: true, root: document.documentElement }, opt);
    const cats = o.cats;
    const fine = matchMedia('(any-pointer: fine)').matches;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

    const cv = document.createElement('canvas');
    cv.className = 'wc-canvas';
    cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:2147483000';
    document.body.append(cv);
    const g = cv.getContext('2d');
    let W = 0, H = 0, dpr = 1;
    function fit() {
      dpr = Math.min(2, devicePixelRatio || 1);
      W = innerWidth; H = innerHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    }
    fit(); addEventListener('resize', fit);

    const menu = document.createElement('div');
    menu.className = 'wc-menu';
    menu.hidden = true;
    menu.innerHTML = '<div class="wc-file">meow.txt</div>' + [['meow', 'Meow'], ['pet', 'Pet the cat'], ['nap', 'Take a nap'], ['next', 'Next cat']].map(([k, t]) => `<button data-k="${k}">${t}</button>`).join('');
    document.body.append(menu);

    const imgs = {};
    function load(n) {
      if (!imgs[n]) { const im = new Image(); im.src = o.base + n + '.webp'; imgs[n] = im; }
      return imgs[n];
    }
    let cat = cats.find(c => c.n === o.cat) || cats[0];
    load(cat.n);

    // state
    const P = { x: W / 2, y: H / 2, seen: false, down: false, btn: -1, overLink: false, overText: false, touch: false };
    const C = { x: W / 2, y: H / 2 + 60, vx: 0, vy: 0, rot: 0, look: 0, hop: 0, squash: 0 };
    let act = null;          // { k, t0, dur }
    let lastInput = now(), lastMove = now(), lastKey = 0;
    let roll = { ang: 0, until: 0, total: 0 };
    let ko = null;           // tumble physics
    const yarn = { on: false, held: false, x: 0, y: 0, vx: 0, vy: 0, ang: 0, rest: 0, fade: 1 };
    let flips = [], lastSign = 0, peak = 0;
    let downAt = null;
    let parts = [];
    let bubble = null;
    let sleeping = false, napAt = null;
    const listeners = {};
    const emit = (k) => (listeners[k] || []).forEach(f => f(k));

    const S = () => o.size;
    const box = () => cat.box; // in full-size px of a 192 x 208 cell
    const catW = () => (box()[2] - box()[0]) / 2 * S();
    const catH = () => (box()[3] - box()[1]) / 2 * S();

    function target() {
      if (P.touch) return { x: P.x, y: P.y - 40 * S() };
      return { x: P.x + 20 * S() + catW() * 0.5, y: P.y + 24 * S() + catH() };
    }

    function start(k, dur) { act = { k, t0: now(), dur }; emit(k); }
    function busy() { return act && now() - act.t0 < act.dur; }

    // ---------- sound ----------
    let ac = null;
    function audio() {
      if (!o.sound) return null;
      try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); } catch { ac = null; }
      return ac;
    }
    function meowSound(pitch = 1) {
      const a = audio(); if (!a) return;
      const t = a.currentTime;
      const osc = a.createOscillator(), vib = a.createOscillator(), vg = a.createGain();
      const f1 = a.createBiquadFilter(), f2 = a.createBiquadFilter(), gn = a.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(420 * pitch, t);
      osc.frequency.exponentialRampToValueAtTime(780 * pitch, t + 0.14);
      osc.frequency.exponentialRampToValueAtTime(480 * pitch, t + 0.5);
      vib.frequency.value = 7; vg.gain.value = 9 * pitch; vib.connect(vg).connect(osc.frequency);
      f1.type = 'bandpass'; f1.Q.value = 3;
      f1.frequency.setValueAtTime(700, t); f1.frequency.linearRampToValueAtTime(1500, t + 0.16); f1.frequency.linearRampToValueAtTime(900, t + 0.5);
      f2.type = 'lowpass'; f2.frequency.value = 3200;
      gn.gain.setValueAtTime(0.0001, t);
      gn.gain.exponentialRampToValueAtTime(0.35, t + 0.04);
      gn.gain.setValueAtTime(0.3, t + 0.32);
      gn.gain.exponentialRampToValueAtTime(0.0001, t + 0.55);
      osc.connect(f1).connect(f2).connect(gn).connect(a.destination);
      osc.start(t); vib.start(t); osc.stop(t + 0.6); vib.stop(t + 0.6);
    }
    function blip(f = 660, d = 0.08, type = 'square', vol = 0.06) {
      const a = audio(); if (!a) return;
      const t = a.currentTime, os = a.createOscillator(), gn = a.createGain();
      os.type = type; os.frequency.setValueAtTime(f, t); os.frequency.exponentialRampToValueAtTime(f * 1.5, t + d);
      gn.gain.setValueAtTime(vol, t); gn.gain.exponentialRampToValueAtTime(0.0001, t + d);
      os.connect(gn).connect(a.destination); os.start(t); os.stop(t + d + 0.02);
    }
    function purr() {
      const a = audio(); if (!a) return;
      const t = a.currentTime, len = 1.2, buf = a.createBuffer(1, a.sampleRate * len, a.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < d.length; i++) { const s = i / a.sampleRate; d[i] = (Math.random() * 2 - 1) * (0.5 + 0.5 * Math.sin(s * Math.PI * 2 * 24)) * Math.min(1, s * 6, (len - s) * 4); }
      const src = a.createBufferSource(), lp = a.createBiquadFilter(), gn = a.createGain();
      src.buffer = buf; lp.type = 'lowpass'; lp.frequency.value = 220; gn.gain.value = 0.5;
      src.connect(lp).connect(gn).connect(a.destination); src.start(t);
    }

    // ---------- particles ----------
    const COL = { pink: '#ff3fa4', cyan: '#3ee6ff', yellow: '#ffe14a', white: '#f4f4f0', grey: '#8d8f96', red: '#ff4d4d' };
    function burst(x, y, n, kind) {
      for (let i = 0; i < n; i++) {
        const a = Math.random() * Math.PI * 2, sp = 0.05 + Math.random() * 0.18;
        parts.push({ kind, x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - (kind === 'dust' ? 0.05 : 0.08), t0: now(), life: 500 + Math.random() * 500, c: kind === 'star' ? [COL.yellow, COL.cyan, COL.pink][i % 3] : kind === 'poof' ? COL.grey : COL.white });
      }
    }
    function zee(x, y) { parts.push({ kind: 'z', x, y, vx: 0.02, vy: -0.03, t0: now(), life: 1600, c: COL.cyan }); }

    function say(text, ms = 1100) { bubble = { text, t0: now(), dur: ms }; }

    // ---------- actions ----------
    const api = {
      meow() { wake(); start('meow', 900); say(Math.random() < 0.2 ? 'mrrp?' : 'meow'); meowSound(0.9 + Math.random() * 0.25); },
      click() { wake(); start('jump', 520); C.vy -= 0.35; burst(C.x, C.y, 6, 'dust'); blip(520, 0.07); },
      right() { wake(); start('startle', 700); C.x += 6; blip(300, 0.1, 'triangle', 0.08); },
      middle() { wake(); start('sparkle', 900); burst(C.x, C.y - catH() * 0.6, 12, 'star'); blip(880, 0.12, 'sine', 0.08); },
      pet() { wake(); start('happy', 1500); say('purr', 1300); purr(); },
      shake() { wake(); start('dizzy', 1400); burst(C.x, C.y - catH(), 8, 'star'); },
      hardShake() { wake(); knockout(); },
      roll() { wake(); roll.ang += 540; roll.total += 540; roll.until = now() + 600; },
      nap() { lastInput = now() - 60000; sleeping = true; napAt = { x: P.x, y: P.y }; emit('nap'); },
      type() { wake(); lastKey = now() + 1600; },
      yarn() { wake(); throwYarn(C.x - 60, C.y - 40, (Math.random() < 0.5 ? -1 : 1) * 1.4, -0.6); },
      next(step = 1) { const i = cats.indexOf(cat); setCat(cats[(i + step + cats.length) % cats.length].n); },
    };
    function setCat(n) {
      const c = cats.find(x => x.n === n); if (!c || c === cat) return;
      burst(C.x, C.y - catH() / 2, 18, 'poof'); blip(440, 0.12, 'triangle', 0.08);
      cat = c; load(n); start('poof', 380); emit('cat');
    }
    function wake() {
      napAt = null;
      if (sleeping) { sleeping = false; start('startle', 450); }
      lastInput = now();
    }
    function knockout() {
      act = null;
      const dir = Math.random() < 0.5 ? -1 : 1;
      ko = { t0: now(), vx: dir * (0.5 + Math.random() * 0.4), vy: -0.9, spin: dir * 0.9, bounces: 0, landed: 0 };
      burst(C.x, C.y - catH() / 2, 14, 'star'); blip(180, 0.25, 'sawtooth', 0.07); meowSound(1.3);
      emit('hardShake');
    }
    function throwYarn(x, y, vx, vy) {
      Object.assign(yarn, { on: true, held: false, x, y, vx, vy, rest: 0, fade: 1 });
    }

    // ---------- input ----------
    const isText = el => el && el.closest && el.closest('input,textarea,select,[contenteditable=""],[contenteditable=true]');
    const isLink = el => el && el.closest && el.closest('a,button,label,summary,[role=button],[data-wc-hover]');
    const inUI = el => el && el.closest && el.closest('.wc-menu,[data-wc-ignore]');

    addEventListener('pointermove', e => {
      const t = now();
      P.touch = e.pointerType === 'touch';
      const dt = Math.max(1, t - lastMove);
      const vx = (e.clientX - P.x) / dt;
      P.x = e.clientX; P.y = e.clientY; lastMove = t;
      if (!P.seen) { P.seen = true; const tg = target(); C.x = tg.x; C.y = tg.y; }
      P.overText = !!isText(e.target); P.overLink = !P.overText && !!isLink(e.target);
      if (napAt && Math.hypot(P.x - napAt.x, P.y - napAt.y) < 80) { /* let it sleep */ } else { napAt = null; wake(); }
      // shake detector
      if (!P.down && Math.abs(vx) > 1.1) {
        const s = Math.sign(vx);
        peak = Math.max(peak, Math.abs(vx));
        if (lastSign && s !== lastSign) flips.push(t);
        lastSign = s;
      }
      flips = flips.filter(f => t - f < 900);
      if (flips.length >= 5 && peak > 3.2 && !ko) { flips = []; peak = 0; api.hardShake(); }
      else if (flips.length >= 3 && !ko && !(act && act.k === 'dizzy' && busy())) { flips = []; api.shake(); }
      if (t - (flips[flips.length - 1] || 0) > 900) peak = 0;
      if (downAt && !yarn.held && Math.hypot(P.x - downAt.x, P.y - downAt.y) > 10 && downAt.btn === 0 && !downAt.ui) {
        yarn.on = true; yarn.held = true; yarn.fade = 1; act = null; emit('yarn');
      }
      if (yarn.held) { yarn.vx = (P.x - yarn.x) / dt; yarn.vy = (P.y - yarn.y) / dt; yarn.x = P.x; yarn.y = P.y; yarn.ang += yarn.vx * dt * 0.05; }
    }, { passive: true });

    addEventListener('pointerdown', e => {
      P.touch = e.pointerType === 'touch';
      P.x = e.clientX; P.y = e.clientY;
      if (!P.seen) { P.seen = true; const tg = target(); C.x = tg.x; C.y = tg.y; }
      audio();
      if (e.target.closest && e.target.closest('.wc-menu')) return;
      menu.hidden = true;
      const ui = !!inUI(e.target) || !!isLink(e.target) || !!isText(e.target);
      downAt = { x: e.clientX, y: e.clientY, btn: e.button, ui, ign: !!inUI(e.target) };
      P.down = true;
      if (e.button === 1) { e.preventDefault(); api.middle(); }
    });
    addEventListener('pointerup', e => {
      P.down = false;
      if (yarn.held) {
        yarn.held = false;
        yarn.vx = clamp(yarn.vx, -2.6, 2.6); yarn.vy = clamp(yarn.vy, -2.6, 2.6);
      } else if (downAt && downAt.btn === 0 && !downAt.ign) {
        api.click();
      }
      downAt = null;
    });
    addEventListener('pointercancel', () => { P.down = false; downAt = null; yarn.held = false; });
    addEventListener('contextmenu', e => {
      if (!o.contextMenu || isText(e.target)) return;
      e.preventDefault();
      api.right();
      menu.hidden = false;
      const r = menu.getBoundingClientRect();
      menu.style.left = Math.min(e.clientX + 6, innerWidth - r.width - 8) + 'px';
      menu.style.top = Math.min(e.clientY + 6, innerHeight - r.height - 8) + 'px';
    });
    menu.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      menu.hidden = true;
      const k = b.dataset.k;
      if (k === 'meow') api.meow(); else if (k === 'pet') api.pet(); else if (k === 'nap') api.nap(); else api.next();
    });
    addEventListener('wheel', e => {
      wake();
      const d = clamp(e.deltaY || e.deltaX, -120, 120) * 1.4;
      roll.ang += d; roll.total += Math.abs(d); roll.until = now() + 380;
      emit('roll');
    }, { passive: true });
    addEventListener('keydown', e => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === 'Escape') { menu.hidden = true; return; }
      if (e.key.length !== 1 && e.key !== 'Backspace' && e.key !== 'Enter') return;
      wake();
      lastKey = now();
      if (!isText(document.activeElement) && o.shortcuts) {
        if (e.key === 'm' || e.key === 'M') api.meow();
        else if (e.key === 'c' || e.key === 'C') api.next();
        else if (e.key === 'n' || e.key === 'N') api.nap();
        else if (e.key === 'y' || e.key === 'Y') api.yarn();
        else return;
        lastKey = 0;
      }
    });
    addEventListener('pointerleave', () => { P.seen = P.seen; });
    document.addEventListener('visibilitychange', () => { last = now(); });

    // ---------- frame choice ----------
    function frame(t) {
      const idleFor = t - lastInput;
      if (ko) {
        if (ko.landed && t - ko.landed > 1700) return [4, Math.min(4, Math.floor((t - ko.landed - 1700) / 90))];
        return [5, [1, 2, 5][Math.floor(t / 140) % 3]];
      }
      if (act && t - act.t0 < act.dur) {
        const e = t - act.t0;
        switch (act.k) {
          case 'jump': return [4, Math.min(4, Math.floor(e / 100))];
          case 'startle': return [5, 0];
          case 'sparkle': return [8, e < 120 ? 0 : 4];
          case 'happy': return [8, 2];
          case 'dizzy': return [5, [1, 2, 5][Math.floor(e / 120) % 3]];
          case 'meow': return [3, Math.min(3, Math.floor(e / 90)) % 4];
          case 'poof': return [8, 1];
        }
      }
      if (sleeping) return [5, [3, 4, 6, 4][Math.floor(t / 520) % 4]];
      if (t - lastKey < 900 && t > lastKey - 2000) return [7, Math.floor(t / 110) % 6];
      if (yarn.on && !yarn.held && yarn.rest && t - yarn.rest < 900) return [8, 2];
      if (yarn.on) {
        const dx = yarn.x - C.x, dy = yarn.y - (C.y - catH() * 0.7);
        if (Math.hypot(dx, dy) < 70 * S()) return [3, Math.floor(t / 110) % 4];
        return look(dx, dy);
      }
      if (roll.until > t) return [6, 1];
      const sp = Math.hypot(C.vx, C.vy);
      if (sp > 0.12) return look(C.vx, C.vy);
      if (P.overLink && !P.touch) return [3, Math.floor(t / 130) % 4];
      if (t - lastMove < 1400) return look(P.x - C.x, P.y - (C.y - catH() * 0.7));
      return [0, Math.floor(t / 170) % 7];
    }
    function look(dx, dy) {
      if (Math.hypot(dx, dy) < 4) return [0, 6];
      const d = Math.round(((Math.atan2(dx, -dy) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 8)) % 16;
      return [d < 8 ? 9 : 10, d % 8];
    }

    // ---------- loop ----------
    let last = now();
    function step() {
      const t = now();
      const dt = Math.min(32, t - last); last = t;
      // sleep
      if (!sleeping && !ko && !yarn.on && t - lastInput > (o.napAfter || 9000)) { sleeping = true; emit('nap'); }
      if (sleeping && napAt) lastInput = Math.min(lastInput, t - 60000);
      if (sleeping && Math.random() < dt / 700) zee(C.x + catW() * 0.3, C.y - catH() * 0.95);

      // yarn physics
      if (yarn.on && !yarn.held) {
        yarn.vy += 0.0026 * dt;
        yarn.x += yarn.vx * dt; yarn.y += yarn.vy * dt;
        const r = 12 * S(), floor = H - r - 4;
        if (yarn.y > floor) { yarn.y = floor; yarn.vy *= -0.45; yarn.vx *= 0.9; if (Math.abs(yarn.vy) < 0.08) yarn.vy = 0; }
        if (yarn.x < r) { yarn.x = r; yarn.vx = Math.abs(yarn.vx) * 0.7; }
        if (yarn.x > W - r) { yarn.x = W - r; yarn.vx = -Math.abs(yarn.vx) * 0.7; }
        if (yarn.y >= floor - 1) yarn.vx *= Math.pow(0.996, dt);
        yarn.ang += yarn.vx * dt * 0.05;
        const still = Math.hypot(yarn.vx, yarn.vy) < 0.03 && yarn.y >= floor - 1;
        const near = Math.hypot(yarn.x - C.x, yarn.y - C.y) < 70 * S();
        if (still && near && !yarn.rest) { yarn.rest = t; blip(700, 0.1, 'sine', 0.07); }
        if (yarn.rest && t - yarn.rest > 900) { yarn.fade -= dt / 500; if (yarn.fade <= 0) { yarn.on = false; yarn.rest = 0; } }
      }

      // cat motion
      if (ko) {
        if (!ko.landed) {
          ko.vy += 0.0028 * dt;
          C.x += ko.vx * dt; C.y += ko.vy * dt; C.rot += ko.spin * dt * 0.02;
          if (C.x < catW() / 2 || C.x > W - catW() / 2) { ko.vx *= -0.7; C.x = clamp(C.x, catW() / 2, W - catW() / 2); }
          if (C.y > H - 6) {
            C.y = H - 6; ko.bounces++; ko.vy *= -0.42; ko.vx *= 0.6;
            burst(C.x, C.y, 6, 'dust'); blip(120, 0.08, 'square', 0.05);
            if (ko.bounces >= 3 || Math.abs(ko.vy) < 0.15) { ko.landed = t; ko.vy = 0; }
          }
        } else {
          C.rot = lerp(C.rot, Math.PI * (Math.round(C.rot / Math.PI) % 2 ? 1 : 0) + (C.rot < 0 ? -0 : 0), 0.15);
          if (Math.random() < dt / 260) parts.push({ kind: 'star', x: C.x + (Math.random() - 0.5) * catW(), y: C.y - catH() * (C.rot % (2 * Math.PI) > 1.5 ? 0.2 : 0.9), vx: 0, vy: -0.03, t0: t, life: 600, c: COL.yellow });
          if (t - ko.landed > 1700) { C.rot = lerp(C.rot, 0, 0.25); }
          if (t - ko.landed > 2200) { ko = null; C.rot = 0; C.vx = 0; C.vy = -0.6; emit('back'); }
        }
      } else {
        let tg = target();
        if (yarn.on) {
          const away = yarn.x < C.x ? 1 : -1;
          tg = { x: yarn.x + away * (yarn.held ? 46 : 30) * S(), y: yarn.held ? yarn.y + catH() * 0.55 : H - 6 };
          if (!yarn.held) tg.y = Math.min(H - 6, Math.max(tg.y, yarn.y + 12 * S()));
        }
        if (!P.seen) tg = { x: C.x, y: C.y };
        const k = yarn.on && !yarn.held ? 0.0005 : 0.0011, c = yarn.on && !yarn.held ? 0.042 : 0.062;
        C.vx += (k * (tg.x - C.x) - c * C.vx) * dt;
        C.vy += (k * (tg.y - C.y) - c * C.vy) * dt;
        C.x += C.vx * dt; C.y += C.vy * dt;
        const sp = Math.hypot(C.vx, C.vy);
        C.hop = sp > 0.12 && !reduce ? C.hop + sp * dt * 0.045 : 0;
        // roll
        if (roll.until > t) C.rot = roll.ang * Math.PI / 180;
        else if (roll.ang) {
          const goal = Math.round(roll.ang / 360) * 360;
          roll.ang = lerp(roll.ang, goal, 0.2);
          if (Math.abs(roll.ang - goal) < 1) {
            roll.ang = 0;
            if (roll.total > 1400) api.shake();
            roll.total = 0;
          }
          C.rot = roll.ang * Math.PI / 180;
        } else {
          const tilt = act && act.k === 'dizzy' && busy() ? Math.sin(t / 70) * 0.18 : clamp(C.vx * 0.12, -0.28, 0.28);
          C.rot = lerp(C.rot, reduce ? 0 : tilt, 0.2);
        }
      }

      draw(t, dt);
      requestAnimationFrame(step);
    }

    function drawArrow(x, y, s) {
      const px = Math.max(1, Math.round(2 * s * dpr)) / dpr;
      for (let r = 0; r < ARROW.length; r++) for (let c = 0; c < ARROW[r].length; c++) {
        const v = ARROW[r][c]; if (v === '.') continue;
        g.fillStyle = v === '1' ? '#0c0d0f' : v === '2' ? '#f4f4f0' : COL.pink;
        g.fillRect(Math.round((x + c * px) * dpr) / dpr, Math.round((y + r * px) * dpr) / dpr, px, px);
      }
    }
    function drawYarn() {
      const r = 12 * S(), a = yarn.fade;
      g.save(); g.globalAlpha = a;
      // thread to the cat's paw
      if (yarn.held || !yarn.rest) {
        g.strokeStyle = COL.red; g.lineWidth = 2;
        g.beginPath(); g.moveTo(yarn.x, yarn.y);
        const px = C.x + (yarn.x < C.x ? -1 : 1) * catW() * 0.3, py = C.y - catH() * 0.25;
        g.quadraticCurveTo((yarn.x + px) / 2, Math.max(yarn.y, py) + 30, px, py);
        g.stroke();
      }
      g.translate(yarn.x, yarn.y); g.rotate(yarn.ang);
      const p = Math.max(2, Math.round(r / 5));
      for (let y = -r; y <= r; y += p) for (let x = -r; x <= r; x += p) {
        const d = Math.hypot(x + p / 2, y + p / 2);
        if (d > r) continue;
        const band = Math.floor((x * 0.7 + y * 0.7 + r * 2) / (p * 1.6)) % 2;
        g.fillStyle = d > r - p ? '#0c0d0f' : band ? COL.red : '#ff8a8a';
        g.fillRect(x, y, p, p);
      }
      g.restore();
    }
    function drawBubble(t) {
      if (!bubble) return;
      const e = t - bubble.t0;
      if (e > bubble.dur) { bubble = null; return; }
      const pop = Math.min(1, e / 90);
      g.save();
      g.font = `${Math.round(13 * Math.max(1, S()))}px Silkscreen, monospace`;
      const w = g.measureText(bubble.text).width + 16, h = 24 * Math.max(1, S());
      const x = Math.round(C.x - w / 2 + catW() * 0.25), y = Math.round(C.y - catH() - h - 14 - (1 - pop) * 6);
      g.globalAlpha = Math.min(1, (bubble.dur - e) / 150);
      g.fillStyle = '#0c0d0f'; g.fillRect(x - 2, y - 2, w + 4, h + 4);
      g.fillStyle = '#f4f4f0'; g.fillRect(x, y, w, h);
      g.fillRect(x + 12, y + h, 6, 4); g.fillStyle = '#0c0d0f'; g.fillRect(x + 10, y + h + 2, 2, 4); g.fillRect(x + 18, y + h, 2, 4);
      g.fillStyle = '#f4f4f0'; g.fillRect(x + 12, y + h + 2, 4, 3);
      g.fillStyle = '#0c0d0f'; g.textBaseline = 'middle'; g.fillText(bubble.text, x + 8, y + h / 2 + 1);
      g.restore();
    }

    function draw(t, dt) {
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.clearRect(0, 0, W, H);
      if (!P.seen && !o.showBeforeMove) return;
      if (yarn.on) drawYarn();

      const im = imgs[cat.n];
      const [row, col] = frame(t);
      const s = S();
      const b = box();
      const hopY = -Math.abs(Math.sin(C.hop)) * 7 * s;
      let sx = 1, sy = 1;
      if (act && act.k === 'jump' && busy()) { const e = (t - act.t0) / act.dur; const j = Math.sin(e * Math.PI); sy = 1 + j * 0.08; sx = 1 - j * 0.06; }
      if (roll.until > t) { sx = sy = 0.86; }
      const jumpY = act && act.k === 'jump' && busy() ? -Math.sin(((t - act.t0) / act.dur) * Math.PI) * 22 * s : 0;
      const shiver = act && act.k === 'startle' && busy() ? Math.sin(t / 18) * 2 : 0;

      g.save();
      // shadow
      if (!ko || ko.landed) {
        g.fillStyle = 'rgba(0,0,0,.28)';
        const sw = catW() * 0.42 * (1 + (hopY + jumpY) / 120);
        g.fillRect(Math.round(C.x - sw), Math.round(C.y - 2), Math.round(sw * 2), 4);
      }
      const cy = C.y - catH() / 2 + hopY + jumpY;
      g.translate(C.x + shiver, cy);
      g.rotate(C.rot);
      g.scale(sx, sy);
      if (im && im.complete && im.naturalWidth) {
        const dw = CW * s, dh = CH * s;
        g.imageSmoothingEnabled = s % 1 !== 0;
        g.imageSmoothingQuality = 'high';
        // place the cat's bounding box centre on the origin
        const ox = -((b[0] + b[2]) / 4) * s, oy = -((b[1] + b[3]) / 4) * s;
        g.drawImage(im, col * CW, row * CH, CW, CH, ox, oy, dw, dh);
      }
      g.restore();

      // particles
      parts = parts.filter(p => t - p.t0 < p.life);
      for (const p of parts) {
        const e = t - p.t0, k = 1 - e / p.life;
        p.x += p.vx * dt; p.y += p.vy * dt;
        if (p.kind === 'dust' || p.kind === 'poof') p.vy += 0.0002 * dt;
        g.globalAlpha = Math.max(0, k);
        g.fillStyle = p.c;
        const z = p.kind === 'poof' ? 6 : p.kind === 'dust' ? 3 : 4;
        if (p.kind === 'z') {
          g.font = `${Math.round(12 + (1 - k) * 8)}px Silkscreen, monospace`;
          g.fillText('z', p.x + Math.sin(e / 200) * 4, p.y);
        } else if (p.kind === 'star') {
          g.fillRect(p.x - z / 2, p.y - z * 1.5, z, z * 3); g.fillRect(p.x - z * 1.5, p.y - z / 2, z * 3, z);
        } else g.fillRect(Math.round(p.x), Math.round(p.y), z, z);
      }
      g.globalAlpha = 1;
      drawBubble(t);
      if (P.seen && fine && !P.touch && !P.overText) drawArrow(P.x, P.y, Math.max(0.75, Math.min(1.25, s)));
    }

    // hide the system cursor (fine pointers only)
    const style = document.createElement('style');
    style.textContent = `@media (any-pointer: fine){html.wc-live,html.wc-live *{cursor:none!important}html.wc-live input,html.wc-live textarea,html.wc-live [contenteditable]{cursor:text!important}}
.wc-menu{position:fixed;z-index:2147483001;min-width:180px;background:#f4f4f0;color:#0c0d0f;border:3px solid #0c0d0f;box-shadow:6px 6px 0 #0c0d0f;padding:4px;font:600 15px/1.2 "Space Grotesk",system-ui,sans-serif}
.wc-menu .wc-file{font:12px Silkscreen,monospace;padding:6px 10px 8px;border-bottom:2px dashed #0c0d0f;margin-bottom:4px}
.wc-menu button{display:block;width:100%;text-align:left;padding:10px 10px;border:0;background:none;font:inherit;color:inherit;min-height:40px}
.wc-menu button:hover,.wc-menu button:focus-visible{background:#3ee6ff;outline:none}`;
    document.head.append(style);
    o.root.classList.add('wc-live');

    requestAnimationFrame(step);

    return Object.assign(api, {
      setCat, get cat() { return cat.n; }, cats,
      setSize(v) { o.size = v; },
      setSound(v) { o.sound = v; if (v) audio(); },
      on(k, f) { (listeners[k] = listeners[k] || []).push(f); },
      sprite: n => o.base + n + '.webp',
    });
  }
  window.WeirdCursor = { create, CW, CH };
})();
