/* Weird Cats rig: a pixel Weird Cat built from a small 3D skeleton.
   Pose -> 3D points -> projected shapes -> low-res canvas -> pixel cleanup (palette, outline, glitch fringe).
   Original code for weirdcats.xyz. */
(() => {
  const { sin, cos, PI, sqrt, max, min, abs, atan2, hypot } = Math;
  const TAU = PI * 2;
  const K = 1.4;
  const ELEV = 24 * PI / 180, CE = cos(ELEV), SE = sin(ELEV);
  const VIEW = { x: 0, y: SE, z: CE };
  const clamp = (v, a, b) => max(a, min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
  const easeOut = t => 1 - (1 - clamp(t, 0, 1)) ** 3;
  const wrap = a => atan2(sin(a), cos(a));

  // ---------- skins ----------
  const SKINS = {
    beanie: {
      name: 'Beanie', body: '#0d0d10', far: '#24242b', belly: null, stripe: null,
      hat: '#ff4a3d', hatDark: '#b8261f', hatLight: '#ff8a6e', collar: null,
      eyes: ['#ffd422', '#ff5fb4'], pupil: '#1a0d12', mouth: '#f4f4f0', mouthStyle: 'zig', eyeStyle: ['sleepy', 'sleepy'],
      outline: '#000000', inner: '#4b2030',
    },
    rusty: {
      name: 'Rusty', body: '#f28a26', far: '#c9661a', belly: '#ffe0b8', stripe: '#b85512',
      hat: '#ff4a3d', hatDark: '#b8261f', hatLight: '#ff8a6e', collar: '#2f7bff', tag: '#ffd422',
      eyes: ['#ffd422', '#3a1608'], pupil: '#3a1608', mouth: '#3a1608', mouthStyle: 'stitch', eyeStyle: ['spiral', 'x'],
      outline: '#1c0d05', inner: '#7a2e10',
    },
  };
  const FRINGE = { red: [255, 43, 43], blue: [47, 91, 255], green: [43, 217, 79] };
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

  // ---------- pose ----------
  const leg = () => ({ s: 0, l: 0, r: 0, o: 0 });
  function rest() {
    return {
      yaw: 0, tumble: 0, roll: 0, lift: 0, len: 0, front: 0, back: 0, breath: 0, shiver: 0,
      head: { yaw: 0, pitch: 0, roll: 0 },
      legs: [leg(), leg(), leg(), leg()],
      tail: { up: 0.95, curl: 0.22, side: 0, sideCurl: 0, wave: 0.12, phase: 0 },
      eyes: { open: 1, look: 0, lookY: 0, happy: 0, dizzy: 0 },
      mouth: 0,
      fx: { zzz: 0, hearts: 0, stars: 0, spinner: 0, meow: 0, purr: 0, hitL: 0, hitR: 0, t: 0 },
    };
  }
  const ANG = new Set(['yaw', 'phase']);
  function mix(a, b, t) {
    if (typeof a === 'number') return a + (b - a) * t;
    if (Array.isArray(a)) return a.map((v, i) => mix(v, b[i], t));
    const o = {};
    for (const k in a) o[k] = ANG.has(k) && typeof a[k] === 'number' ? a[k] + wrap(b[k] - a[k]) * t : mix(a[k], b[k], t);
    return o;
  }
  function set(p, o) {
    for (const k in o) {
      if (o[k] && typeof o[k] === 'object' && !Array.isArray(o[k])) set(p[k], o[k]);
      else if (Array.isArray(o[k])) o[k].forEach((v, i) => v && set(p[k][i], v));
      else p[k] = o[k];
    }
    return p;
  }
  const make = o => set(rest(), o || {});

  // stock poses
  const SIT = { back: 0.62, front: -0.05, legs: [{ s: 0.1 }, { s: 0.1 }, { s: 0.3 }, { s: 0.3 }], tail: { up: -0.15, curl: 0.05, side: 0.9, sideCurl: 0.45, wave: 0.05 } };
  const LIE = { back: 0.66, front: 0.62, head: { pitch: -0.12 }, legs: [{ s: 0.2 }, { s: 0.2 }, { s: 0.2 }, { s: 0.2 }], tail: { up: -0.25, curl: 0, side: 1.0, sideCurl: 0.3, wave: 0.04 } };
  const SLEEP = { back: 0.7, front: 0.68, head: { pitch: -0.3, yaw: 0.7, roll: 0.35 }, eyes: { open: 0 }, legs: [{ s: 0.25 }, { s: 0.25 }, { s: 0.2 }, { s: 0.2 }], tail: { up: -0.25, curl: 0, side: 1.5, sideCurl: 0.38, wave: 0.02 } };

  // ---------- clips ----------
  // f(t, p) mutates pose p (from rest()) at time t (seconds since clip start)
  const C = {};
  C.idle = { dur: 2.4, loop: true, f(t, p) {
    const k = t / 2.4 * TAU;
    p.breath = sin(k * 2) * 0.5 + 0.5;
    p.tail.wave = 0.18; p.tail.phase = k;
    p.head.yaw = sin(k) * 0.12; p.head.pitch = sin(k * 2) * 0.03;
    if (t % 2.4 > 1.9 && t % 2.4 < 2.05) p.eyes.open = 0.1;
  } };
  C.walk = { dur: 0.8, loop: true, f(t, p) {
    const k = t / 0.8 * TAU;
    [0, PI, PI, 0].forEach((ph, i) => { p.legs[i].s = sin(k + ph) * 0.75; p.legs[i].l = max(0, cos(k + ph)) * 2.2; });
    p.lift = abs(sin(k)) * 0.8; p.head.pitch = sin(k * 2) * 0.04;
    p.tail.wave = 0.3; p.tail.phase = k; p.tail.up = 0.85;
  } };
  C.run = { dur: 0.48, loop: true, f(t, p) {
    const k = t / 0.48 * TAU;
    const fr = sin(k), bk = sin(k + 2.4);
    p.legs[0].s = fr * 1.25; p.legs[1].s = sin(k + 0.4) * 1.25;
    p.legs[2].s = bk * 1.3; p.legs[3].s = sin(k + 2.8) * 1.3;
    p.legs.forEach((l, i) => { l.l = max(0, cos(k + [0, 0.4, 2.4, 2.8][i])) * 3; });
    p.lift = max(0, sin(k + 1.2)) * 3.2;
    p.front = -sin(k) * 0.12; p.back = sin(k) * 0.12;
    p.head.pitch = -0.1 + sin(k) * 0.06;
    p.tail.up = 0.35; p.tail.curl = 0.12; p.tail.wave = 0.35; p.tail.phase = k;
  } };
  C.sit = { dur: 0.7, loop: false, hold: true, f(t, p) {
    const e = easeOut(t / 0.55);
    set(p, mix(rest(), make(SIT), e));
    p.tail.phase = t * 2; p.tail.wave = 0.06;
  } };
  C.loading = { dur: 1.2, loop: true, f(t, p) {
    set(p, make(SIT));
    const a = t / 1.2 * TAU;
    p.fx.spinner = 1; p.fx.t = a;
    p.head.yaw = sin(a) * 0.55; p.head.pitch = 0.18 + cos(a) * 0.08;
    p.eyes.look = sin(a) * 0.8; p.eyes.lookY = -0.6;
    p.tail.phase = a; p.tail.wave = 0.08;
  } };
  C.lieDown = { dur: 0.9, loop: false, hold: true, f(t, p) {
    const a = easeOut(t / 0.45), b = easeOut((t - 0.3) / 0.5);
    set(p, mix(rest(), make(SIT), a));
    if (t > 0.3) set(p, mix(make(SIT), make(LIE), b));
  } };
  C.sleep = { dur: 2.8, loop: true, f(t, p) {
    set(p, make(SLEEP));
    const k = t / 2.8 * TAU;
    p.breath = sin(k) * 0.5 + 0.5; p.lift = sin(k) * 0.3;
    p.fx.zzz = 1; p.fx.t = t;
  } };
  C.wakeUp = { dur: 1.5, loop: false, f(t, p) {
    const a = easeOut(t / 0.35), b = easeOut((t - 0.35) / 0.45), c = easeOut((t - 0.85) / 0.6);
    set(p, mix(make(SLEEP), make(LIE), a));
    p.eyes.open = t < 0.25 ? 0 : t < 0.35 ? 0.4 : 1;
    if (t > 0.35) { set(p, mix(make(LIE), make({ back: 0.05, front: 0.55, legs: [{ s: 0.9 }, { s: 0.9 }, { s: -0.3 }, { s: -0.3 }], head: { pitch: 0.2 }, tail: { up: 1.3, curl: 0.15 } }), b)); p.mouth = sin(clamp((t - 0.4) / 0.4, 0, 1) * PI) * 0.8; p.eyes.happy = p.mouth > 0.3 ? 1 : 0; }
    if (t > 0.85) set(p, mix(make({ back: 0.05, front: 0.55, legs: [{ s: 0.9 }, { s: 0.9 }, { s: -0.3 }, { s: -0.3 }], head: { pitch: 0.2 }, tail: { up: 1.3, curl: 0.15 } }), rest(), c));
  } };
  function paw(t, p, which) {
    set(p, make({ back: 0.45, front: 0.1 }));
    const up = sin(clamp(t / 0.32, 0, 1) * PI / 2), down = clamp((t - 0.32) / 0.12, 0, 1), back = easeOut((t - 0.5) / 0.3);
    const legs = which === 'both' ? [0, 1] : [which === 'left' ? 0 : 1];
    for (const i of legs) {
      const l = p.legs[i];
      l.r = up * (1 - back); l.l = (up * 6 - down * 6) * (1 - back); l.s = 0.4 * up * (1 - back);
    }
    if (which === 'both') { p.back = 0.55; p.front = lerp(0.1, -0.45, up * (1 - down)) ; }
    p.head.pitch = -0.25 * up * (1 - back); p.eyes.look = which === 'left' ? 0.5 : which === 'right' ? -0.5 : 0; p.eyes.lookY = 0.8;
    if (down > 0 && back < 1) { if (which !== 'right') p.fx.hitL = 1 - back; if (which !== 'left') p.fx.hitR = 1 - back; }
    p.tail.up = 0.6; p.tail.wave = 0.35; p.tail.phase = t * 9;
  }
  C.leftPaw = { dur: 0.85, loop: false, f(t, p) { paw(t, p, 'left'); } };
  C.rightPaw = { dur: 0.85, loop: false, f(t, p) { paw(t, p, 'right'); } };
  C.bothPaws = { dur: 0.95, loop: false, f(t, p) { paw(t, p, 'both'); } };
  C.spinFall = { dur: 2.2, loop: false, hold: true, f(t, p) {
    const s = clamp(t / 1.0, 0, 1);
    p.yaw = s * s * TAU * 2;
    p.legs.forEach((l, i) => { l.s = sin(t * 30 + i) * 0.3 * s; });
    p.tail.up = 0.2; p.tail.wave = 0.5; p.tail.phase = t * 14;
    p.eyes.dizzy = s; p.head.roll = sin(t * 12) * 0.2 * s;
    if (t > 1.0) {
      const f = easeOut((t - 1.0) / 0.35);
      p.yaw = TAU * 2 + f * 0.6;
      p.roll = f * PI / 2 * (1 + sin(clamp((t - 1.35) / 0.3, 0, 1) * PI) * 0.12);
      p.lift = f * 1.5;
      p.legs.forEach((l, i) => { l.s = (i < 2 ? 0.5 : -0.4) * f; l.r = 0.2 * f; });
      p.tail.up = 0; p.tail.wave = 0.08; p.tail.side = 0.6;
      p.head.pitch = -0.2 * f; p.head.roll = 0;
      p.fx.stars = 1; p.fx.t = t;
    }
  } };
  C.purrTurn = { dur: 2.0, loop: false, f(t, p) {
    const s = ease(t / 2.0);
    p.yaw = s * TAU;
    [0, PI, PI, 0].forEach((ph, i) => { const k = t * 9 + ph; p.legs[i].s = sin(k) * 0.35 * sin(s * PI); p.legs[i].l = max(0, cos(k)) * 1.4 * sin(s * PI); });
    p.eyes.happy = 1; p.tail.up = 1.45; p.tail.curl = 0.35; p.tail.wave = 0.22; p.tail.phase = t * 6;
    p.head.roll = sin(t * 4) * 0.15; p.shiver = 1;
    p.fx.hearts = 1; p.fx.purr = 1; p.fx.t = t;
  } };
  C.stretch = { dur: 1.8, loop: false, f(t, p) {
    const a = easeOut(t / 0.5), hold = t > 0.5 && t < 1.2, b = easeOut((t - 1.2) / 0.5);
    const st = make({ front: 0.62, back: -0.08, legs: [{ s: 1.25, r: 0.25 }, { s: 1.25, r: 0.25 }, { s: -0.35 }, { s: -0.35 }], head: { pitch: 0.35 }, tail: { up: 1.45, curl: 0.1, wave: 0.05 }, eyes: { happy: 1 }, mouth: 0.9 });
    set(p, mix(rest(), st, a));
    if (hold) { p.mouth = 0.9; p.eyes.happy = 1; }
    if (t > 1.2) set(p, mix(st, rest(), b));
  } };
  C.meow = { dur: 1.1, loop: false, f(t, p) {
    set(p, make(SIT));
    const m = sin(clamp((t - 0.12) / 0.6, 0, 1) * PI);
    p.mouth = m; p.head.pitch = 0.35 * m; p.eyes.happy = m > 0.4 ? 1 : 0;
    p.tail.up = 0.3; p.tail.wave = 0.2; p.tail.phase = t * 8;
    p.fx.meow = m > 0.15 ? 1 : 0; p.fx.t = t;
  } };
  C.roll = { dur: 0.9, loop: true, f(t, p) {
    set(p, make({ back: 0.45, front: 0.45, len: 0.75, head: { pitch: -0.9 }, eyes: { open: 0 }, legs: [{ s: -0.3, l: 4 }, { s: -0.3, l: 4 }, { s: 0.6, l: 4 }, { s: 0.6, l: 4 }], tail: { up: -1.2, curl: -0.6, side: 0, sideCurl: 0.5, wave: 0 } }));
    p.tumble = t / 0.9 * TAU; p.lift = 3;
  } };
  const CLIPS = ['idle', 'walk', 'run', 'sit', 'loading', 'lieDown', 'sleep', 'wakeUp', 'leftPaw', 'rightPaw', 'bothPaws', 'spinFall', 'purrTurn', 'stretch', 'meow', 'roll'];
  const LABEL = { idle: 'Idle', walk: 'Walk', run: 'Run', sit: 'Sit', loading: 'Loading', lieDown: 'Lie down', sleep: 'Sleep', wakeUp: 'Wake up', leftPaw: 'Left paw', rightPaw: 'Right paw', bothPaws: 'Both paws', spinFall: 'Spin and fall', purrTurn: 'Purr and turn', stretch: 'Stretch', meow: 'Meow', roll: 'Roll' };
  function sample(name, t) {
    const c = C[name], p = rest();
    let tt = t;
    if (c.loop) tt = ((t % c.dur) + c.dur) % c.dur; else tt = clamp(t, 0, c.dur);
    c.f(tt, p);
    return p;
  }

  // ---------- geometry ----------
  const V = (x, y, z) => ({ x, y, z });
  const add = (a, b) => V(a.x + b.x, a.y + b.y, a.z + b.z);
  const sub = (a, b) => V(a.x - b.x, a.y - b.y, a.z - b.z);
  const mul = (a, k) => V(a.x * k, a.y * k, a.z * k);
  const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
  const vlerp = (a, b, t) => V(lerp(a.x, b.x, t), lerp(a.y, b.y, t), lerp(a.z, b.z, t));
  const rX = (p, a) => { const c = cos(a), s = sin(a); return V(p.x, p.y * c + p.z * s, p.z * c - p.y * s); };
  const rY = (p, a) => { const c = cos(a), s = sin(a); return V(p.x * c + p.z * s, p.y, -p.x * s + p.z * c); };
  const rZ = (p, a) => { const c = cos(a), s = sin(a); return V(p.x * c - p.y * s, p.x * s + p.y * c, p.z); };

  // build the cat: returns { shapes, bones, root }
  function build(pose, skin, dir) {
    const S = skin;
    const yaw = (dir || 0) + pose.yaw;
    const breath = pose.breath || 0;
    const hC = 10.5 * (1 - pose.front), hP = 9.8 * (1 - pose.back);
    const bl = 5.5 * (1 - (pose.len || 0));
    const chest = V(0, hC + breath * 0.35, bl), pelvis = V(0, hP, -bl);
    // body space -> world space
    const tumblePivot = V(0, 8, 0), rollPivot = V(0, 6, 0);
    const shiver = pose.shiver ? sin(pose.fx.t * 60) * 0.25 : 0;
    function W(p) {
      let q = p;
      if (pose.tumble) q = add(rX(sub(q, tumblePivot), pose.tumble), tumblePivot);
      if (pose.roll) q = add(rZ(sub(q, rollPivot), pose.roll), rollPivot);
      q = rY(q, yaw);
      return V(q.x + shiver, q.y + pose.lift, q.z);
    }
    function Wv(v) { let q = v; if (pose.tumble) q = rX(q, pose.tumble); if (pose.roll) q = rZ(q, pose.roll); return rY(q, yaw); }
    const shapes = [], bones = [];
    const P = p => ({ x: p.x * K, y: (-p.y * CE + p.z * SE) * K, d: p.z * CE + p.y * SE });
    const ball = (p, r, col, tag, bias = 0) => { const w = W(p), q = P(w); shapes.push({ k: 'ball', x: q.x, y: q.y, r: r * K, col, d: q.d + bias, tag }); return w; };
    const cap = (a, b, r1, r2, col, bias = 0) => { const wa = W(a), wb = W(b), qa = P(wa), qb = P(wb); shapes.push({ k: 'cap', a: qa, b: qb, r1: r1 * K, r2: r2 * K, col, d: (qa.d + qb.d) / 2 + bias }); };

    // torso
    ball(chest, 6.4 + breath * 0.25, S.body, 'chest');
    ball(pelvis, 6.1, S.body, 'pelvis');
    cap(chest, pelvis, 6.2, 5.9, S.body);
    if (S.belly) ball(add(chest, V(0, -1.6, 3.4)), 4.2, S.belly, 'belly', 0.6);
    if (S.stripe) {
      for (const z of [-3.5, 0, 3.5]) {
        const top = vlerp(pelvis, chest, (z + 5.5) / 11);
        cap(add(top, V(-3.6, 5.2, 0)), add(top, V(3.6, 5.2, 0)), 1.1, 1.1, S.stripe, 0.4);
      }
    }
    bones.push([W(chest), W(pelvis)]);

    // legs: FL FR BL BR (cat's left = +x when facing the viewer)
    const LL = 8;
    const attach = [V(3.7, -1.5, 1.5), V(-3.7, -1.5, 1.5), V(3.9, -1.2, -1.5), V(-3.9, -1.2, -1.5)];
    for (let i = 0; i < 4; i++) {
      const front = i < 2, l = pose.legs[i];
      const A = add(front ? chest : pelvis, attach[i]);
      const h = A.y;
      let paw = V(A.x * 1.02, 0, A.z);
      if (h < LL) paw.z += sqrt(max(0, LL * LL - h * h)) * (front ? 0.85 : 0.9);
      else paw.y = h - LL;
      paw.z += l.s * 4.2 + l.r * 6.5;
      paw.y += l.l + l.r * 6;
      paw.x += l.o;
      const dist = hypot(paw.x - A.x, paw.y - A.y, paw.z - A.z);
      const bend = sqrt(max(0, (LL / 2) ** 2 - (dist / 2) ** 2));
      const knee = add(vlerp(A, paw, 0.5), mul(front ? V(0, 0.2, -1) : V(0, 0.35, 1), bend));
      const wFar = Wv(V(attach[i].x, 0, 0)).z < 0;
      const col = wFar ? S.far : S.body;
      cap(A, knee, front ? 3.0 : 3.5, 2.4, col, wFar ? -2 : 0);
      cap(knee, paw, 2.3, 1.9, col, wFar ? -2 : 0.2);
      ball(add(paw, V(0, 0.4, 0.6)), 2.3, col, 'paw', wFar ? -2 : 0.3);
      bones.push([W(A), W(knee)], [W(knee), W(paw)]);
    }

    // tail
    {
      const T = pose.tail;
      let p = add(pelvis, V(0, 2.5, -5));
      let pitch = T.up, yawT = T.side;
      const n = 10, seg = 2.5;
      const pts = [p];
      for (let i = 0; i < n; i++) {
        const w = T.wave * sin(T.phase - i * 0.55);
        const d = V(sin(yawT + w) * cos(pitch), sin(pitch), -cos(yawT + w) * cos(pitch));
        p = add(p, mul(d, seg));
        if (p.y < 0.6 - (pose.lift || 0) && !pose.roll && !pose.tumble) p.y = 0.6;
        pts.push(p);
        pitch += T.curl; yawT += T.sideCurl;
      }
      for (let i = 0; i < n; i++) {
        const r1 = lerp(2.1, 1.3, i / n), r2 = lerp(2.1, 1.3, (i + 1) / n);
        const col = S.stripe && i % 3 === 1 ? S.stripe : S.body;
        cap(pts[i], pts[i + 1], r1, r2, col, -0.4);
        bones.push([W(pts[i]), W(pts[i + 1])]);
      }
    }

    // neck + head
    const H = pose.head;
    const neck = add(chest, V(0, 3.5, 2.2));
    const look = clamp(-sin(yaw) * 0.75, -0.75, 0.75) * (cos(yaw) > -0.2 ? 1 : 0.4);
    const hy = H.yaw + look;
    const hdir = v => Wv(rY(rX(rZ(v, H.roll), H.pitch), hy));
    let headC = add(neck, rY(rX(V(0, 6, 2.4), H.pitch), hy));
    cap(chest, neck, 4.6, 4.2, S.body);
    const R = 9.6;
    const hw = ball(headC, R, S.body, 'head');
    bones.push([W(chest), W(neck)], [W(neck), hw]);
    const hq = P(hw);
    const f = hdir(V(0, 0, 1)), u = hdir(V(0, 1, 0)), r = hdir(V(1, 0, 0));
    const onHead = (lat, lon, rad = R) => add(hw, add(add(mul(f, cos(lat) * cos(lon) * rad), mul(r, cos(lat) * sin(lon) * rad)), mul(u, sin(lat) * rad)));
    const norm = (lat, lon) => add(add(mul(f, cos(lat) * cos(lon)), mul(r, cos(lat) * sin(lon))), mul(u, sin(lat)));
    const vis = (lat, lon) => dot(norm(lat, lon), VIEW);
    const face = [];
    // collar
    if (S.collar) {
      const cN = add(neck, V(0, 0.6, 0.5));
      for (let i = 0; i < 16; i++) {
        const a = i / 16 * TAU, b = (i + 1) / 16 * TAU;
        cap(add(cN, V(cos(a) * 4.7, 0.4 * sin(a), sin(a) * 4.7)), add(cN, V(cos(b) * 4.7, 0.4 * sin(b), sin(b) * 4.7)), 0.9, 0.9, S.collar, 0.2);
      }
      ball(add(cN, V(0, -1.4, 5)), 1.3, S.tag, 'tag', 0.6);
    }
    // muzzle
    if (S.belly) {
      const lat = -0.48, lon = 0;
      if (vis(lat, lon) > -0.1) { const q = P(onHead(lat, lon, R * 0.8)); shapes.push({ k: 'ball', x: q.x, y: q.y, r: 2.9 * K, col: S.belly, d: hq.d + 0.4 }); }
    }
    // eyes
    const E = pose.eyes;
    [[-0.12, 0.43, 0], [-0.12, -0.43, 1]].forEach(([lat, lon, i]) => {
      const v = vis(lat, lon);
      if (v < 0.12) return;
      const q = P(onHead(lat, lon));
      face.push({ k: 'eye', i, x: q.x, y: q.y, sq: clamp(v * 1.2, 0.35, 1) * K, d: hq.d + 0.5 + v });
    });
    {
      const lat = -0.5, v = vis(lat, 0);
      if (v > 0.15) { const q = P(onHead(lat, 0)); face.push({ k: 'mouth', x: q.x, y: q.y, sq: clamp(v * 1.2, 0.35, 1) * K, d: hq.d + 0.6 }); }
    }
    // beanie: spherical cap, tilted a bit back
    {
      const tilt = -0.12, latRim = 0.3, RH = R * 1.05;
      const hu = add(mul(u, cos(tilt)), mul(f, sin(tilt))), hf = add(mul(f, cos(tilt)), mul(u, -sin(tilt)));
      const on = (lat, lon, rad) => add(hw, add(add(mul(hf, cos(lat) * cos(lon) * rad), mul(r, cos(lat) * sin(lon) * rad)), mul(hu, sin(lat) * rad)));
      const nr = (lat, lon) => add(add(mul(hf, cos(lat) * cos(lon)), mul(r, cos(lat) * sin(lon))), mul(hu, sin(lat)));
      const pts = [];
      for (let la = latRim; la <= PI / 2 + 0.01; la += 0.2) for (let lo = 0; lo < TAU; lo += PI / 12) pts.push(P(on(la, lo, RH)));
      for (let lo = 0; lo < TAU; lo += PI / 24) pts.push(P(on(latRim - 0.08, lo, RH * 1.03)));
      shapes.push({ k: 'hull', pts: hull(pts), col: S.hat, d: hq.d + 2 });
      const lines = [];
      // rim
      for (let lo = 0; lo < TAU; lo += PI / 14) {
        if (dot(nr(latRim - 0.04, lo + PI / 28), VIEW) < 0) continue;
        lines.push({ a: P(on(latRim - 0.03, lo, RH * 1.04)), b: P(on(latRim - 0.03, lo + PI / 14, RH * 1.04)), col: S.hatDark, w: 1.4 });
      }
      // ribs
      for (let lo = -PI; lo < PI; lo += PI / 6) {
        if (dot(nr(0.5, lo), VIEW) < 0.15) continue;
        lines.push({ a: P(on(latRim + 0.1, lo, RH * 1.01)), b: P(on(1.15, lo, RH * 1.01)), col: S.hatDark, w: 0.9 });
      }
      shapes.push({ k: 'lines', lines, d: hq.d + 2.1 });
      const top = add(hw, mul(hu, RH * 1.02));
      const tq = P(top);
      shapes.push({ k: 'ball', x: tq.x, y: tq.y, r: 1.5 * K, col: S.hat, d: hq.d + 2.2 + (dot(hu, VIEW) > 0 ? 1 : -3) });
      shapes.push({ k: 'ball', x: tq.x + 0.6, y: tq.y - 0.8, r: 0.9 * K, col: S.hatLight, d: hq.d + 2.3 + (dot(hu, VIEW) > 0 ? 1 : -3) });
    }
    face.forEach(s => shapes.push(s));
    const ground = P(V(0, 0, 0));
    return { shapes, bones: bones.map(([a, b]) => [P(a), P(b)]), head: hq, R: R * K, ground, yaw };
  }

  function hull(pts) {
    const p = pts.map(q => [q.x, q.y]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
    for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }

  // ---------- pixel renderer ----------
  const PW = 112, PH = 104, GX = 56, GY = 82;
  function renderer() {
    const cv = document.createElement('canvas'); cv.width = PW; cv.height = PH;
    const g = cv.getContext('2d', { willReadFrequently: true });
    const out = document.createElement('canvas'); out.width = PW; out.height = PH;
    const go = out.getContext('2d');
    function draw(pose, skin, dir, opt = {}) {
      const S = SKINS[skin] || skin;
      const m = build(pose, S, dir);
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, PW, PH);
      g.translate(GX, GY);
      m.shapes.sort((a, b) => a.d - b.d);
      for (const s of m.shapes) paint(g, s, S, pose, m);
      // pixel cleanup
      const img = g.getImageData(0, 0, PW, PH), d = img.data;
      const pal = palette(S);
      const solid = new Uint8Array(PW * PH);
      for (let i = 0; i < PW * PH; i++) {
        const a = d[i * 4 + 3];
        if (a < 110) { d[i * 4 + 3] = 0; continue; }
        const r = d[i * 4] * 255 / a, gg = d[i * 4 + 1] * 255 / a, b = d[i * 4 + 2] * 255 / a;
        let best = pal[0], bd = 1e9;
        for (const c of pal) { const e = (c[0] - r) ** 2 + (c[1] - gg) ** 2 + (c[2] - b) ** 2; if (e < bd) { bd = e; best = c; } }
        d[i * 4] = best[0]; d[i * 4 + 1] = best[1]; d[i * 4 + 2] = best[2]; d[i * 4 + 3] = 255; solid[i] = 1;
      }
      const ol = hex(S.outline);
      const ring = new Uint8Array(PW * PH);
      for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) {
        const i = y * PW + x; if (solid[i]) continue;
        if ((x > 0 && solid[i - 1]) || (x < PW - 1 && solid[i + 1]) || (y > 0 && solid[i - PW]) || (y < PH - 1 && solid[i + PW])) { ring[i] = 1; d[i * 4] = ol[0]; d[i * 4 + 1] = ol[1]; d[i * 4 + 2] = ol[2]; d[i * 4 + 3] = 255; }
      }
      if (opt.fringe !== false) {
        const full = i => solid[i] || ring[i];
        for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) {
          const i = y * PW + x; if (full(i)) continue;
          let c = null;
          if (y > 0 && full(i - PW)) c = FRINGE.green;
          else if (x < PW - 1 && full(i + 1)) c = FRINGE.red;
          else if (x > 0 && full(i - 1)) c = FRINGE.blue;
          if (c) { d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = 255; }
        }
      }
      go.clearRect(0, 0, PW, PH);
      // shadow
      if (opt.shadow !== false) {
        const lift = max(0, pose.lift) + (pose.roll ? 0 : 0);
        const w = (pose.roll ? 15 : 12) * (1 - min(0.5, lift / 14)), hgt = 3;
        go.fillStyle = 'rgba(0,0,0,.22)';
        go.fillRect(Math.round(GX - w), GY - 1, Math.round(w * 2), hgt);
        go.fillRect(Math.round(GX - w + 2), GY - 2, Math.round(w * 2 - 4), hgt + 2);
      }
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.putImageData(img, 0, 0);
      go.drawImage(cv, 0, 0);
      fx(go, pose, m, S);
      return { canvas: out, model: m };
    }
    return { draw, canvas: out, W: PW, H: PH, GX, GY };
  }
  function palette(S) {
    const list = [S.body, S.far, S.belly, S.stripe, S.hat, S.hatDark, S.hatLight, S.collar, S.tag, S.eyes[0], S.eyes[1], S.pupil, S.mouth, S.outline, S.inner, '#ffffff', '#ff8fc0'].filter(Boolean);
    return [...new Set(list)].map(hex);
  }

  function paint(g, s, S, pose, m) {
    if (s.k === 'ball') { g.fillStyle = s.col; g.beginPath(); g.arc(s.x, s.y, s.r, 0, TAU); g.fill(); return; }
    if (s.k === 'cap') {
      const { a, b, r1, r2 } = s, dx = b.x - a.x, dy = b.y - a.y, L = hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
      g.fillStyle = s.col; g.beginPath();
      g.moveTo(a.x + nx * r1, a.y + ny * r1); g.lineTo(b.x + nx * r2, b.y + ny * r2); g.lineTo(b.x - nx * r2, b.y - ny * r2); g.lineTo(a.x - nx * r1, a.y - ny * r1); g.closePath(); g.fill();
      g.beginPath(); g.arc(a.x, a.y, r1, 0, TAU); g.arc(b.x, b.y, r2, 0, TAU); g.fill();
      return;
    }
    if (s.k === 'hull') { g.fillStyle = s.col; g.beginPath(); s.pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); return; }
    if (s.k === 'lines') { g.lineCap = 'round'; for (const l of s.lines) { g.strokeStyle = l.col; g.lineWidth = l.w; g.beginPath(); g.moveTo(l.a.x, l.a.y); g.lineTo(l.b.x, l.b.y); g.stroke(); } return; }
    if (s.k === 'eye') return eye(g, s, S, pose);
    if (s.k === 'mouth') return mouth(g, s, S, pose);
  }
  function px(g, x, y, w = 1, h = 1) { g.fillRect(Math.round(x), Math.round(y), w, h); }
  function eye(g, s, S, pose) {
    const E = pose.eyes, i = s.i, col = S.eyes[i], style = S.eyeStyle[i];
    const w = Math.max(1.5, 2.9 * s.sq), h = 3.4, x = s.x, y = s.y;
    if (E.open < 0.3 || (E.happy > 0.5)) {
      g.fillStyle = S.inner;
      if (E.happy > 0.5) { px(g, x - w, y, 1, 1); px(g, x - w + 1, y - 1, Math.max(1, Math.round(w * 2) - 2), 1); px(g, x + w - 1, y, 1, 1); }
      else px(g, x - w, y, Math.round(w * 2), 1);
      return;
    }
    if (E.dizzy > 0.5) {
      g.strokeStyle = col === S.pupil ? '#ffd422' : col; g.lineWidth = 1;
      g.beginPath(); g.ellipse(x, y, w, h * 0.8, 0, 0, TAU); g.stroke(); g.fillStyle = S.pupil; px(g, x - 0.5, y - 0.5, 2, 2);
      return;
    }
    if (style === 'x') {
      g.fillStyle = col;
      for (let k = -2; k <= 2; k++) { px(g, x + k * s.sq * 0.8 - 0.5, y + k - 0.5, 2, 1); px(g, x + k * s.sq * 0.8 - 0.5, y - k - 0.5, 2, 1); }
      return;
    }
    g.fillStyle = col;
    g.beginPath(); g.ellipse(x, y, w, h, 0, 0, TAU); g.fill();
    if (style === 'spiral') {
      g.strokeStyle = S.pupil; g.lineWidth = 1; g.beginPath(); g.ellipse(x, y, w * 0.55, h * 0.5, 0, 0, TAU); g.stroke();
      g.fillStyle = S.pupil; px(g, x - 0.5 + E.look * 0.6, y - 0.5);
      return;
    }
    // sleepy lid (Beanie)
    g.fillStyle = S.pupil;
    px(g, x - 1 + E.look * 1.2 * s.sq / 1.4, y - 0.5 + (E.lookY || 0) * 0.8, 2, 3);
    g.fillStyle = S.body;
    const lid = h * 0.8 * E.open;
    g.fillRect(x - w - 1, y - h - 1, w * 2 + 2, (h + 1) + (h * 0.15) - lid + 0.6);
  }
  function mouth(g, s, S, pose) {
    const x = s.x, y = s.y, w = 2.6 * s.sq;
    if (pose.mouth > 0.15) {
      g.fillStyle = S.inner; g.beginPath(); g.ellipse(x, y + 0.6, Math.max(1.2, 1.9 * s.sq), 0.8 + pose.mouth * 1.8, 0, 0, TAU); g.fill();
      g.fillStyle = '#ff8fc0'; px(g, x - 0.5, y + 1 + pose.mouth);
      return;
    }
    g.fillStyle = S.mouth;
    if (S.mouthStyle === 'zig') { px(g, x - w, y - 1); px(g, x - w / 2, y); px(g, x, y - 1); px(g, x + w / 2, y); px(g, x + w, y - 1); }
    else { g.fillRect(Math.round(x - w), Math.round(y), Math.round(w * 2), 1); for (let k = -1; k <= 1; k++) px(g, x + k * w * 0.7, y - 1, 1, 3); }
  }

  // effects drawn after the pixel cleanup (no outline)
  const HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'];
  const STAR = ['..#..', '.###.', '#####', '.###.', '..#..'];
  const ZED = ['####', '..#.', '.#..', '####'];
  function stamp(g, map, x, y, col, k = 1) {
    g.fillStyle = col;
    for (let r = 0; r < map.length; r++) for (let c = 0; c < map[r].length; c++) if (map[r][c] === '#') g.fillRect(Math.round(x) + c * k, Math.round(y) + r * k, k, k);
  }
  function fx(g, pose, m, S) {
    const F = pose.fx, t = F.t || 0, h = m.head;
    const hx = GX + h.x, hy = GY + h.y;
    if (F.zzz) for (let i = 0; i < 3; i++) {
      const k = ((t * 0.45 + i / 3) % 1);
      g.globalAlpha = k < 0.15 ? k / 0.15 : 1 - (k - 0.15) / 0.85;
      stamp(g, ZED, hx + 6 + k * 8 + sin(k * 6 + i) * 2, hy - 8 - k * 16, '#3ee6ff');
    }
    if (F.hearts) for (let i = 0; i < 2; i++) {
      const k = ((t * 0.7 + i / 2) % 1);
      g.globalAlpha = 1 - k;
      stamp(g, HEART, hx + (i ? 7 : -13) + sin(k * 7) * 1.5, hy - 10 - k * 12, '#ff3fa4');
    }
    if (F.stars) for (let i = 0; i < 4; i++) {
      const a = t * 4 + i / 4 * TAU;
      g.globalAlpha = 0.6 + 0.4 * sin(a * 2);
      stamp(g, STAR, hx + cos(a) * 11 - 2, hy - 8 + sin(a) * 3.5 - 2, i % 2 ? '#ffe14a' : '#3ee6ff');
    }
    if (F.spinner) for (let i = 0; i < 8; i++) {
      const a = (F.t || 0) * 1 + i / 8 * TAU;
      g.globalAlpha = 0.25 + 0.75 * ((i / 8));
      g.fillStyle = '#ffe14a';
      g.fillRect(Math.round(GX + cos(a) * 22) - 1, Math.round(GY - 14 + sin(a) * 9) - 1, 3, 3);
    }
    if (F.hitL || F.hitR) {
      g.globalAlpha = 1; g.fillStyle = '#ffe14a';
      const fwd = { x: sin(m.yaw), y: cos(m.yaw) * SE };
      for (const side of [F.hitL ? 1 : 0, F.hitR ? -1 : 0]) {
        if (!side) continue;
        const k = side === 1 ? F.hitL : F.hitR;
        const cx = GX + fwd.x * 13 + cos(m.yaw) * side * 4, cy = GY + fwd.y * 13 - 1;
        for (let j = 0; j < 5; j++) { const a = -PI / 2 + (j - 2) * 0.55, rr = 4 + (1 - k) * 5; g.fillRect(Math.round(cx + cos(a) * rr), Math.round(cy + sin(a) * rr * 0.7), 2, 2); }
      }
    }
    g.globalAlpha = 1;
  }

  // facing angle for a screen direction (dx right, dy down)
  const yawFor = (dx, dy) => atan2(dx, dy / SE);
  const DIRS = [['S', 0], ['SE', PI / 4], ['E', PI / 2], ['NE', 3 * PI / 4], ['N', PI], ['NW', -3 * PI / 4], ['W', -PI / 2], ['SW', -PI / 4]];

  window.WCRig = { rest, make, mix, set, sample, CLIPS, LABEL, C, SKINS, renderer, build, yawFor, DIRS, PW, PH, GX, GY, TAU };
})();
