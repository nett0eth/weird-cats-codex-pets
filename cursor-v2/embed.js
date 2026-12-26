/* Weird Cursor embed: a pixel Weird Cat follows the pointer on any page.
   Usage: <script src="weird-cursor.js" data-cat="beanie" data-scale="2" defer></script>
   Needs rig.js loaded first (the build script joins both into weird-cursor.js).
   Original code for weirdcats.xyz. */
(() => {
  const R = window.WCRig; if (!R || window.__weirdCursor) return; window.__weirdCursor = true;
  const me = document.currentScript || document.querySelector('script[data-cat]');
  const opt = me ? me.dataset : {};
  let skin = R.SKINS[opt.cat] ? opt.cat : 'beanie';
  const SC = Math.max(1, Math.min(4, +(opt.scale || 2)));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cv = document.createElement('canvas');
  cv.setAttribute('aria-hidden', 'true');
  Object.assign(cv.style, { position: 'fixed', inset: '0', width: '100vw', height: '100vh', pointerEvents: 'none', zIndex: 2147483647, imageRendering: 'pixelated' });
  const g = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1;
  function fit() { dpr = devicePixelRatio || 1; W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; }
  const rr = R.renderer();
  const now = () => performance.now();
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const c = { x: -200, y: -200, yaw: R.yawFor(-1, 1), clip: 'idle', t: 0, act: null, then: null, idle: 0, pose: R.rest(), from: null, blend: 1, seen: false };
  const P = { x: 0, y: 0 };
  function play(name, then) { c.from = c.pose; c.blend = 0; c.clip = name; c.t = 0; c.act = name; c.then = then || null; c.idle = 0; }
  const sleeping = () => c.clip === 'sleep' || c.clip === 'lieDown';
  function act(name) { if (sleeping()) { play('wakeUp'); return; } play(name); }
  let flips = [], lastSign = 0, lastT = now();
  addEventListener('pointermove', e => {
    const t = now(), dt = Math.max(1, t - lastT), vx = (e.clientX - P.x) / dt; lastT = t;
    P.x = e.clientX; P.y = e.clientY;
    if (!c.seen) { c.seen = true; c.x = P.x - 18 * SC; c.y = P.y + 26 * SC; }
    if (Math.abs(vx) > 1.1) { const s = Math.sign(vx); if (lastSign && s !== lastSign) flips.push(t); lastSign = s; }
    flips = flips.filter(f => t - f < 900);
    if (flips.length >= 6 && c.act !== 'spinFall') { flips = []; play('spinFall'); }
    else if (flips.length === 3 && !c.act) play('purrTurn');
  }, { passive: true });
  addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') act(e.button === 2 ? 'rightPaw' : e.button === 1 ? 'bothPaws' : 'leftPaw'); }, { passive: true });
  addEventListener('wheel', () => { if (c.act !== 'roll' && !sleeping()) play('roll'); if (c.act === 'roll') c.rollUntil = now() + 400; }, { passive: true });
  function update(dt) {
    c.t += dt / 1000;
    const C = R.C[c.clip];
    if (c.act) {
      const done = c.act === 'roll' ? now() > (c.rollUntil || 0) && c.t > C.dur : c.t >= C.dur;
      if (done) { const n = c.then; c.act = null; c.then = null; if (n) play(n); if (n === 'sleep') c.act = null; }
    }
    if (!c.act && c.clip !== 'sleep') {
      // the mouse pointer stays visible and leads; the cat stops beside it, on the side it came from
      if (c.x < P.x - 4) c.side = -1; else if (c.x > P.x + 4) c.side = 1;
      const tx = P.x + (c.side || -1) * 18 * SC, ty = P.y + 26 * SC;
      const dx = tx - c.x, dy = ty - c.y, d = Math.hypot(dx, dy);
      if (c.seen && d > 12) {
        const run = d > 160, sp = (run ? 0.42 : 0.15) * Math.min(1, d / 40), mv = Math.min(d, sp * dt);
        c.x += dx / d * mv; c.y += dy / d * mv;
        const want = R.yawFor(dx, dy), df = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw));
        c.yaw += clamp(df, -0.012 * dt, 0.012 * dt);
        const clip = run ? 'run' : 'walk';
        if (c.clip !== clip) { const k = c.t; c.from = c.pose; c.blend = 0; c.clip = clip; c.t = k; }
        c.t += mv / (run ? 52 : 34) * R.C[clip].dur - dt / 1000; c.idle = 0;
      } else {
        c.idle += dt;
        if (c.idle > 900) { const f = R.yawFor(Math.sin(c.yaw) >= 0 ? 1 : -1, 1), df = Math.atan2(Math.sin(f - c.yaw), Math.cos(f - c.yaw)); if (Math.cos(df) < 0.75) c.yaw += clamp(df, -0.004 * dt, 0.004 * dt); }
        if (c.idle > 25000) play('lieDown', 'sleep');
        else { const want = c.idle > 6000 ? 'sit' : 'idle'; if (c.clip !== want) { c.from = c.pose; c.blend = 0; c.clip = want; c.t = 0; } }
      }
    } else if (c.clip === 'sleep' && Math.hypot(P.x - c.x, P.y + 26 * SC - c.y) > 140) play('wakeUp');
    let p = R.sample(c.clip, R.C[c.clip].loop ? c.t : Math.min(c.t, R.C[c.clip].dur));
    if (c.blend < 1 && c.from) { c.blend = Math.min(1, c.blend + dt / 200); p = R.mix(c.from, p, c.blend); }
    p.fx.loud = 0.6; c.pose = p;
  }
  let last = now();
  function frame() {
    const t = now(), dt = Math.min(40, t - last); last = t;
    update(dt);
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.imageSmoothingEnabled = false;
    if (c.seen) { const { canvas } = rr.draw(c.pose, skin, c.yaw); g.imageSmoothingEnabled = !!canvas._k; g.imageSmoothingQuality = "high"; g.drawImage(canvas, Math.round(c.x - R.GX * SC), Math.round(c.y - R.GY * SC), R.PW * SC, R.PH * SC); }
    requestAnimationFrame(frame);
  }
  function start() { if (reduce) return; fit(); addEventListener('resize', fit); document.body.append(cv); requestAnimationFrame(frame); }
  window.WeirdCursor = { setCat(s) { if (R.SKINS[s]) skin = s; }, cats: Object.keys(R.SKINS) };
  if (document.body) start(); else addEventListener('DOMContentLoaded', start);
})();
