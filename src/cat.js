/* The cat's brain for the desktop app (adapted from the weirdcats.xyz page embed).
   Positions are screen coordinates. The window is just big enough for the cat and
   follows it around; art.js draws each frame (see the interface there). */
(async () => {
  const D = window.desk, S = await D.init(), A = await window.loadArt(S.pack);
  const cv = document.getElementById('cv'), g = cv.getContext('2d');
  const cats = A.pack.cats.map(c => c.id);
  const now = () => performance.now();
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  let skin = cats.includes(S.cat) ? S.cat : cats[0];
  const SC = (S.scale || 1.5) * A.base;
  let displays = S.displays || [];
  D.size(A.W * SC, A.H * SC);

  let dpr = 0;
  function fit() { dpr = devicePixelRatio || 1; cv.width = Math.round(A.W * SC * dpr); cv.height = Math.round(A.H * SC * dpr); }
  fit(); addEventListener('resize', fit);

  // the real mouse pointer always stays visible and leads; the cat walks up and stops beside it,
  // on the side it came from and down on the "floor" (same rule as weirdcats.xyz/cursor)
  const K = SC / 0.75, SIDE = 36 * K, DOWN = 52 * K;
  const P = { x: S.pointer.x, y: S.pointer.y };
  const c = { x: P.x - SIDE, y: P.y + DOWN, side: -1, yaw: A.yawFor(-1, 1), clip: 'idle', t: 0, act: null, then: null, idle: 0, sigAt: 10000, sigDone: false };

  // keep the cat's feet on a screen even when the pointer is at the bottom edge
  function target() {
    const d = displays.find(b => P.x >= b.x && P.x < b.x + b.width && P.y >= b.y && P.y < b.y + b.height);
    const sd = c.x < P.x - 4 ? -1 : c.x > P.x + 4 ? 1 : (c.side || -1); c.side = sd;
    const ty = P.y + DOWN;
    return { x: P.x + sd * SIDE, y: d ? Math.min(ty, d.y + d.height - 6 * SC) : ty };
  }

  function play(name, then) { if (!A.has(name)) return; c.clip = name; c.t = 0; c.act = name; c.then = then || null; c.idle = 0; }
  const sleeping = () => c.clip === 'sleep' || c.clip === 'lieDown';
  function act(name) { if (sleeping()) { play('wakeUp'); return; } play(name); }

  // shaking the mouse left and right makes the cat dizzy
  let flips = [], lastSign = 0, lastT = now();
  D.on('pointer', p => {
    const t = now(), dt = Math.max(1, t - lastT), vx = (p.x - P.x) / dt; lastT = t;
    P.x = p.x; P.y = p.y;
    if (Math.abs(vx) > 1.1) { const s = Math.sign(vx); if (lastSign && s !== lastSign) flips.push(t); lastSign = s; }
    flips = flips.filter(f => t - f < 900);
    if (flips.length >= 6 && c.act !== 'spinFall') { flips = []; play('spinFall'); }
    else if (flips.length === 3 && !c.act) play('purrTurn');
  });
  const paw = n => A.has(n) ? n : 'leftPaw';
  D.on('click', b => act(b === 'right' ? paw('rightPaw') : b === 'middle' ? paw('bothPaws') : 'leftPaw'));
  D.on('wheel', () => { if (c.act !== 'roll' && !sleeping()) play('roll'); if (c.act === 'roll') c.rollUntil = now() + 400; });
  D.on('settings', s => { if (cats.includes(s.cat) && s.cat !== skin) { skin = s.cat; play('meow'); } });
  D.on('displays', d => { displays = d; });

  function update(dt) {
    c.t += dt / 1000;
    if (c.act) {
      const dur = A.dur(c.clip), done = c.act === 'roll' ? now() > (c.rollUntil || 0) && c.t > dur : c.t >= dur;
      if (done) { const n = c.then; c.act = null; c.then = null; if (n) play(n); if (n === 'sleep') c.act = null; }
    }
    const T = target();
    if (!c.act && c.clip !== 'sleep') {
      const dx = T.x - c.x, dy = T.y - c.y, d = Math.hypot(dx, dy);
      if (d > 2000) { c.x = T.x; c.y = T.y; } // pointer jumped to another screen: hop along
      else if (d > 12) {
        const run = d > 160, sp = (run ? 0.42 : 0.15) * Math.min(1, d / 40) * Math.max(1, d / 400), mv = Math.min(d, sp * dt);
        c.x += dx / d * mv; c.y += dy / d * mv;
        const want = A.yawFor(dx, dy), df = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw));
        c.yaw += clamp(df, -0.012 * dt, 0.012 * dt);
        const clip = run && A.has('run') ? 'run' : 'walk';
        c.clip = clip;
        c.t += mv / (run ? 52 : 34) * A.dur(clip) - dt / 1000; c.idle = 0; c.sigDone = false; c.sigAt = 8000 + Math.random() * 10000;
      } else {
        c.idle += dt;
        if (c.idle > 900) { const f = A.yawFor(Math.sin(c.yaw) >= 0 ? 1 : -1, 1), df = Math.atan2(Math.sin(f - c.yaw), Math.cos(f - c.yaw)); if (Math.cos(df) < 0.75) c.yaw += clamp(df, -0.004 * dt, 0.004 * dt); }
        if (c.idle > 25000) play('lieDown', 'sleep');
        else if (c.idle > c.sigAt && !c.sigDone && A.has('signature')) { c.sigDone = true; play('signature'); c.idle = c.sigAt + 1; }
        else { const want = c.idle > 6000 && A.has('sit') ? 'sit' : 'idle'; if (c.clip !== want) { c.clip = want; c.t = 0; } }
      }
    } else if (c.clip === 'sleep' && Math.hypot(T.x - c.x, T.y - c.y) > 120) play('wakeUp');
  }

  let last = now(), px = null, py = null;
  function frame() {
    const t = now(), dt = Math.min(40, t - last); last = t;
    update(dt);
    const wx = Math.round(c.x - A.GX * SC), wy = Math.round(c.y - A.GY * SC);
    if (wx !== px || wy !== py) { px = wx; py = wy; D.place(wx, wy); }
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.imageSmoothingEnabled = SC * dpr < 1; // big art shrinks smoothly, small art stays crisp
    const canvas = A.draw(skin, c.clip, c.t, c.yaw, dt);
    g.drawImage(canvas, 0, 0, cv.width, cv.height);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
