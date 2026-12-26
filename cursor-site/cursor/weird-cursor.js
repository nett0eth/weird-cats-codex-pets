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
    lucky: {
      name: 'Lucky', body: '#f7f1e8', far: '#d9d0c4', belly: null, ear: '#f7f1e8', earIn: '#ffb3c7', earR: '#f08a24',
      patch: { col: '#f08a24', lat: 0.62, lon: -0.9, r: 5.2 }, tailCol: '#f7f1e8', tailTip: '#f08a24',
      collar: '#15151a', studs: '#ffffff', tongue: true,
      eyes: ['#ffd422', '#15151a'], pupil: '#15151a', mouth: '#15151a', mouthStyle: 'cat', eyeStyle: ['round', 'star'],
      outline: '#141414', inner: '#7a2e3a',
    },
    tux: {
      name: 'Tux', body: '#121216', far: '#2a2a31', belly: '#f7f5f0', muzzle: '#f7f5f0', ear: '#121216', earIn: '#ff9fb8', paw: '#f7f5f0', pawFar: '#d8d4cc',
      tongue: true,
      eyes: ['#3ee6ff', '#f7f5f0'], pupil: '#121216', mouth: '#121216', mouthStyle: 'cat', eyeStyle: ['round', 'closed'],
      outline: '#000000', inner: '#7a2e3a',
    },
    stereo: {
      name: 'Stereo', body: '#f2dcc0', far: '#d8bf9f', belly: null, muzzle: '#7a4a32', ear: '#7a4a32', earIn: '#5a3222', paw: '#7a4a32', pawFar: '#5f3825', tailCol: '#7a4a32',
      glasses: ['#ffffff', '#38c6ff', '#ff3b3b'],
      eyes: ['#38c6ff', '#ff3b3b'], pupil: '#2a1a12', mouth: '#2a1a12', mouthStyle: 'cat', eyeStyle: ['glasses', 'glasses'],
      outline: '#1d120c', inner: '#5a2030',
    },
    hypno: {
      name: 'Hypno', body: '#6c6d74', far: '#55565c', belly: null, stripe: '#48494f', ear: '#6c6d74', earIn: '#ff9fb8',
      tongue: true, drool: '#6fd84a', lid: '#6c6d74',
      eyes: ['#3ee6ff', '#ff5fb4'], pupil: '#1d1d22', mouth: '#1d1d22', mouthStyle: 'cat', eyeStyle: ['sleepy', 'spiral'],
      outline: '#101014', inner: '#7a2e3a',
    },
    glitch: {
      name: 'Glitch', body: '#f7f1e8', far: '#d9d0c4', belly: null, ear: '#f7f1e8', earIn: '#ffb3c7', tailCol: '#f7f1e8', tailTip: '#ffffff',
      collar: '#15151a', studs: '#ffffff',
      eyes: ['#3ee6ff', '#15151a'], pupil: '#15151a', mouth: '#15151a', mouthStyle: 'stitch', eyeStyle: ['spiral', 'x'],
      outline: '#141414', inner: '#7a2e3a',
    },
  };
  const FRINGE = { red: [255, 43, 43], blue: [47, 91, 255], green: [43, 217, 79] };
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

  // ---------- pose ----------
  const leg = () => ({ s: 0, l: 0, r: 0, o: 0 });
  function rest() {
    return {
      yaw: 0, tumble: 0, roll: 0, lift: 0, len: 0, front: 0, back: 0, breath: 0, shiver: 0, hatDown: 0,
      head: { yaw: 0, pitch: 0, roll: 0 },
      legs: [leg(), leg(), leg(), leg()],
      tail: { up: 0.95, curl: 0.22, side: 0, sideCurl: 0, wave: 0.12, phase: 0 },
      eyes: { open: 1, look: 0, lookY: 0, happy: 0, dizzy: 0 },
      mouth: 0,
      fx: { zzz: 0, hearts: 0, stars: 0, spinner: 0, meow: 0, purr: 0, hitL: 0, hitR: 0, t: 0, loud: 1, rings: 0, coin: -1, laptop: 0, notes: 0, cup: -1, glitch: 0, vanish: 0 },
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
  const SIT = { back: 0.75, front: -0.2, legs: [{ s: 0.1 }, { s: 0.1 }, { s: 0.3 }, { s: 0.3 }], tail: { up: -0.08, curl: 0, side: 1.35, sideCurl: 0.06, wave: 0.05 } };
  const LIE = { back: 0.66, front: 0.62, head: { pitch: -0.12 }, legs: [{ s: 0.2 }, { s: 0.2 }, { s: 0.2 }, { s: 0.2 }], tail: { up: -0.25, curl: 0, side: 1.0, sideCurl: 0.3, wave: 0.04 } };
  const SLEEP = { back: 0.7, front: 0.68, head: { pitch: -0.08, yaw: 0.25, roll: 0.1 }, eyes: { open: 0 }, legs: [{ s: 0.25 }, { s: 0.25 }, { s: 0.2 }, { s: 0.2 }], tail: { up: -0.25, curl: 0, side: 1.5, sideCurl: 0.38, wave: 0.02 } };
  const CROUCH = { front: 0.3, back: 0.35, head: { pitch: -0.1 } };

  // ---------- clips ----------
  // f(t, p) mutates pose p (from rest()) at time t (seconds since clip start). frames = sprite sheet frame count.
  const C = {};
  C.idle = { dur: 2.4, frames: 24, loop: true, f(t, p) {
    const k = t / 2.4 * TAU;
    p.breath = sin(k * 2) * 0.5 + 0.5;
    p.tail.wave = 0.18; p.tail.phase = k;
    p.head.yaw = sin(k) * 0.12; p.head.pitch = sin(k * 2) * 0.03;
    if (t % 2.4 > 1.9 && t % 2.4 < 2.05) p.eyes.open = 0.1;
  } };
  C.walk = { dur: 0.65, frames: 16, loop: true, f(t, p) {
    const k = t / 0.65 * TAU;
    [0, PI, PI, 0].forEach((ph, i) => { p.legs[i].s = sin(k + ph) * 1.1; p.legs[i].l = max(0, cos(k + ph)) * 3.5; });
    p.lift = abs(sin(k)) * 0.9; p.head.pitch = sin(k * 2) * 0.04;
    p.tail.wave = 0.3; p.tail.phase = k; p.tail.up = 1.0; p.tail.curl = 0.3;
  } };
  C.run = { dur: 0.4, frames: 12, loop: true, f(t, p) {
    const k = t / 0.4 * TAU;
    p.legs[0].s = sin(k) * 1.4; p.legs[1].s = sin(k + 0.4) * 1.4;
    p.legs[2].s = sin(k + 2.4) * 1.4; p.legs[3].s = sin(k + 2.8) * 1.4;
    p.legs.forEach((l, i) => { l.l = max(0, cos(k + [0, 0.4, 2.4, 2.8][i])) * 3.6; });
    p.lift = max(0, sin(k + 1.2)) * 3.6;
    p.front = -sin(k) * 0.3; p.back = sin(k) * 0.3;
    p.head.pitch = -0.12 + sin(k) * 0.06;
    p.tail.up = 0.15; p.tail.curl = 0; p.tail.wave = 0.25; p.tail.phase = k;
  } };
  C.sit = { dur: 3.5, frames: 32, loop: false, hold: true, f(t, p) {
    set(p, mix(rest(), make(SIT), easeOut(t / 0.6)));
    p.tail.phase = t * 2.2; p.tail.wave = t > 0.6 ? 0.1 + 0.12 * max(0, sin((t - 1.6) * 3)) : 0.05;
    if ((t > 1.4 && t < 1.55) || (t > 2.9 && t < 3.05)) p.eyes.open = 0.1;
    p.head.yaw = t > 0.6 ? sin((t - 0.6) * 1.3) * 0.15 : 0;
  } };
  C.loading = { dur: 1.6, frames: 16, loop: true, f(t, p) {
    set(p, make(SIT));
    const a = t / 1.6 * TAU;
    p.fx.spinner = 1; p.fx.t = t;
    p.head.pitch = 0.12; p.eyes.lookY = -1; p.eyes.look = sin(a) * 0.3;
    p.tail.phase = a; p.tail.wave = 0.08;
  } };
  C.lieDown = { dur: 1.6, frames: 16, loop: false, hold: true, f(t, p) {
    const a = easeOut(t / 0.45), b = easeOut((t - 0.4) / 0.5), c = easeOut((t - 1.0) / 0.5);
    set(p, mix(rest(), make(SIT), a));
    if (t > 0.4) set(p, mix(make(SIT), make(LIE), b));
    if (t > 1.0) set(p, mix(make(LIE), make(SLEEP), c));
  } };
  C.sleep = { dur: 2.8, frames: 16, loop: true, f(t, p) {
    set(p, make(SLEEP));
    const k = t / 2.8 * TAU;
    p.breath = sin(k) * 0.5 + 0.5; p.lift = sin(k) * 0.3;
    p.fx.zzz = 1; p.fx.t = t;
  } };
  const BOW = { back: 0.05, front: 0.55, legs: [{ s: 0.9 }, { s: 0.9 }, { s: -0.3 }, { s: -0.3 }], head: { pitch: 0.2 }, tail: { up: 1.3, curl: 0.15 } };
  C.wakeUp = { dur: 1.6, frames: 16, loop: false, f(t, p) {
    const a = easeOut(t / 0.4), b = easeOut((t - 0.4) / 0.45), c = easeOut((t - 1.0) / 0.55);
    set(p, mix(make(SLEEP), make(LIE), a));
    p.eyes.open = t < 0.25 ? 0 : 1;
    if (t > 0.4) set(p, mix(make(LIE), make(BOW), b));
    if (t > 1.0) { set(p, mix(make(BOW), rest(), c)); if (t > 1.3) p.eyes.open = 0.45; }
  } };
  function paw(t, p, which) {
    const both = which === 'both', D = both ? 0.6 : 0.5;
    const wind = easeOut(t / (both ? 0.2 : 0.15)), hitT = both ? 0.2 : 0.15, hit = clamp((t - hitT) / 0.08, 0, 1), rec = easeOut((t - hitT - 0.12) / (D - hitT - 0.12));
    const legs = both ? [0, 1] : [which === 'left' ? 0 : 1];
    // windup: rear back, paw(s) up to head height
    p.front = lerp(lerp(0, both ? -0.9 : -0.25, wind), 0.3, hit) * (1 - rec);
    p.back = (both ? 0.3 : 0.1) * (1 - rec);
    p.lift = (both ? 3 * wind * (1 - hit) : 0);
    p.head.pitch = lerp(lerp(0, -0.2, wind), 0.12, hit) * (1 - rec);
    for (const i of legs) {
      const l = p.legs[i];
      l.r = lerp(2.3 * wind, 1.5, hit) * (1 - rec);
      l.l = lerp(9 * wind, 0, hit) * (1 - rec);
      if (both) l.o = (i === 0 ? 3 : -3) * wind * (1 - hit);
    }
    p.eyes.lookY = 0.8 * (1 - rec); p.eyes.look = which === 'left' ? 0.4 : which === 'right' ? -0.4 : 0;
    if (hit > 0 && rec < 1) { const k = 1 - rec; if (which !== 'right') p.fx.hitL = k; if (which !== 'left') p.fx.hitR = k; }
    p.tail.up = 1.0; p.tail.wave = 0.35; p.tail.phase = t * 12;
  }
  C.leftPaw = { dur: 0.5, frames: 16, loop: false, f(t, p) { paw(t, p, 'left'); } };
  C.rightPaw = { dur: 0.5, frames: 16, loop: false, f(t, p) { paw(t, p, 'right'); } };
  C.bothPaws = { dur: 0.6, frames: 20, loop: false, f(t, p) { paw(t, p, 'both'); } };
  C.spinFall = { dur: 2.6, frames: 32, loop: false, f(t, p) {
    const s = clamp(t / 1.0, 0, 1);
    p.yaw = s * s * TAU * 2;
    p.legs.forEach((l, i) => { l.s = sin(t * 30 + i) * 0.3 * s; });
    p.tail.up = 0.3; p.tail.wave = 0.5; p.tail.phase = t * 14;
    p.eyes.dizzy = s; p.head.roll = sin(t * 12) * 0.2 * s;
    if (t > 1.0) {
      const f = easeOut((t - 1.0) / 0.3), r = easeOut((t - 2.1) / 0.45);
      const on = f * (1 - r);
      p.yaw = TAU * 2 + 0.5 * f;
      p.roll = PI * 0.95 * on + sin(clamp((t - 1.3) / 0.25, 0, 1) * PI) * 0.15 * (1 - r);
      p.front = 0.45 * on + CROUCH.front * r; p.back = 0.45 * on + CROUCH.back * r;
      p.lift = 2.5 * on;
      p.legs.forEach((l, i) => { l.s = sin(t * 3 + i) * 0.12 * on; l.l = 0; l.r = 0; });
      p.tail.up = 0; p.tail.curl = 0; p.tail.wave = 0.05 + 0.2 * r; p.tail.side = 0.3 * on;
      p.head.pitch = 1.1 * on - 0.1 * r; p.head.roll = 0;
      p.eyes.dizzy = t < 2.1 ? 1 : 0; p.eyes.open = t >= 2.1 ? 0.45 : 1;
      if (t < 2.1) { p.fx.stars = 1; p.fx.t = t; }
    }
  } };
  C.purrTurn = { dur: 2.3, frames: 40, loop: false, f(t, p) {
    const s = ease(t / 2.3);
    p.yaw = s * TAU;
    [0, PI, PI, 0].forEach((ph, i) => { const k = t * 9 + ph; p.legs[i].s = sin(k) * 0.35 * sin(s * PI); p.legs[i].l = max(0, cos(k)) * 1.6 * sin(s * PI); });
    p.eyes.happy = 1; p.tail.up = 1.45; p.tail.curl = 0.35; p.tail.wave = 0.22; p.tail.phase = t * 6;
    p.head.roll = sin(t * 4) * 0.15; p.shiver = 1;
    p.fx.hearts = 1; p.fx.purr = 1; p.fx.t = t;
  } };
  C.stretch = { dur: 2.2, frames: 24, loop: false, f(t, p) {
    const a = easeOut(t / 0.45), b = easeOut((t - 1.75) / 0.45);
    const st = make({ front: 0.62, back: -0.08, legs: [{ s: 1.25, r: 0.25 }, { s: 1.25, r: 0.25 }, { s: -0.35 }, { s: -0.35 }], head: { pitch: 0.35 }, tail: { up: 1.45, curl: 0.1, wave: 0.05 } });
    set(p, mix(rest(), st, a));
    if (t > 1.45 && t < 1.85) p.eyes.happy = 1;
    if (t > 1.75) set(p, mix(st, rest(), b));
  } };
  C.meow = { dur: 1.0, frames: 28, loop: false, f(t, p) {
    const m = sin(clamp((t - 0.08) / 0.7, 0, 1) * PI);
    p.mouth = m; p.head.pitch = 0.5 * m; p.eyes.happy = m > 0.35 ? 1 : 0;
    p.tail.up = 1.1; p.tail.wave = 0.2; p.tail.phase = t * 8;
    p.fx.meow = m > 0.12 ? min(1, m * 1.6) : 0; p.fx.t = t;
  } };
  C.roll = { dur: 0.7, frames: 12, loop: true, f(t, p) {
    set(p, make({ back: 0.6, front: 0.6, len: 0.9, head: { pitch: -1.3 }, eyes: { open: 0 }, legs: [{ s: -0.3, l: 4 }, { s: -0.3, l: 4 }, { s: 0.6, l: 4 }, { s: 0.6, l: 4 }], tail: { up: -1.2, curl: -0.6, side: 0, sideCurl: 0.5, wave: 0 } }));
    p.tumble = t / 0.7 * TAU; p.lift = 2.2;
  } };

  // ---------- signature moves: one per cat ----------
  C.hatPull = { dur: 1.9, frames: 24, loop: false, f(t, p) {
    set(p, SIT);
    const up = ease((t - 0.1) / 0.35) * (1 - ease((t - 1.45) / 0.3)), down = ease((t - 0.3) / 0.3) * (1 - ease((t - 1.4) / 0.35));
    for (const i of [0, 1]) { p.legs[i].r = 1.4 * up; p.legs[i].l = 9 * up; p.legs[i].o = (i ? -1 : 1) * 1.5 * up; }
    p.hatDown = down; p.head.pitch = 0.25 * down; p.shiver = down > 0.9 ? 1 : 0;
    p.tail.wave = 0.25; p.tail.phase = t * 9; p.fx.t = t;
  } };
  C.hypnotize = { dur: 2.2, frames: 28, loop: false, f(t, p) {
    set(p, SIT);
    const k = ease(t / 0.3) * (1 - ease((t - 1.9) / 0.3));
    p.head.roll = sin(t * 7) * 0.22 * k; p.head.yaw = cos(t * 7) * 0.12 * k; p.head.pitch = 0.1 * k;
    p.tail.up = 0.4; p.tail.wave = 0.45 * k; p.tail.phase = t * 7;
    p.fx.rings = k; p.fx.t = t;
  } };
  C.glitchTp = { dur: 1.6, frames: 24, loop: false, f(t, p) {
    const g = t < 0.55 ? (sin(t * 40) > 0.3 ? 0.5 : 0.15) * (t / 0.55) : t < 1.1 ? 1 : max(0, 1 - (t - 1.1) / 0.45);
    p.fx.glitch = g; p.fx.vanish = t > 0.62 && t < 0.86 ? 1 : 0; p.fx.t = t;
    p.eyes.dizzy = t > 0.9 && t < 1.3 ? 1 : 0; p.shiver = g > 0.4 ? 1 : 0;
    p.lift = t > 0.86 && t < 1.05 ? 2 * (1 - (t - 0.86) / 0.19) : 0;
  } };
  C.coinFlip = { dur: 1.9, frames: 24, loop: false, f(t, p) {
    set(p, SIT);
    const flick = ease((t - 0.1) / 0.15) * (1 - ease((t - 0.3) / 0.2)), catchP = ease((t - 1.15) / 0.15) * (1 - ease((t - 1.6) / 0.25));
    p.legs[1].r = 1.6 * max(flick, catchP); p.legs[1].l = 7 * max(flick, catchP);
    const c = clamp((t - 0.25) / 1.0, 0, 1);
    p.fx.coin = t > 0.25 && t < 1.3 ? c : -1;
    p.head.pitch = -0.45 * sin(c * PI) * (t < 1.3 ? 1 : 0);
    p.eyes.lookY = -sin(c * PI); p.eyes.happy = t > 1.35 && t < 1.8 ? 1 : 0;
    p.fx.stars = t > 1.3 && t < 1.8 ? 1 : 0; p.fx.t = t;
  } };
  C.typing = { dur: 2.4, frames: 24, loop: true, f(t, p) {
    set(p, SIT); p.front = 0.25; p.head.pitch = 0.35;
    const a = sin(t * TAU * 5), b = sin(t * TAU * 5 + PI);
    p.legs[0].r = 0.9; p.legs[1].r = 0.9; p.legs[0].l = 2 + max(0, a) * 2; p.legs[1].l = 2 + max(0, b) * 2;
    p.eyes.lookY = 0.7; p.tail.up = 0.6; p.tail.wave = 0.15; p.tail.phase = t * 5;
    p.fx.laptop = 1; p.fx.t = t;
  } };
  C.dance = { dur: 2.0, frames: 24, loop: true, f(t, p) {
    const b = t / 0.5 * TAU, s = sin(b);
    p.lift = abs(sin(b / 2 * 2)) * 2.2; p.yaw = s * 0.35; p.head.roll = -s * 0.3; p.head.pitch = 0.1 * abs(s);
    p.legs[0].l = max(0, s) * 6; p.legs[0].r = max(0, s) * 0.8; p.legs[1].l = max(0, -s) * 6; p.legs[1].r = max(0, -s) * 0.8;
    p.tail.up = 1.1; p.tail.wave = 0.5; p.tail.phase = t * 9; p.eyes.happy = 1;
    p.fx.notes = 1; p.fx.t = t;
  } };
  C.cupKnock = { dur: 2.2, frames: 28, loop: false, f(t, p) {
    const reach = ease((t - 0.2) / 0.5) * (1 - ease((t - 0.85) / 0.15)), swipe = clamp((t - 0.8) / 0.12, 0, 1) * (1 - ease((t - 1.05) / 0.3));
    p.legs[1].r = 1.2 * reach + 2.2 * swipe; p.legs[1].l = 3 * reach + 4 * swipe; p.legs[1].o = -3 * swipe;
    p.head.pitch = 0.25 * reach; p.eyes.look = -0.5 * reach;
    const done = ease((t - 1.3) / 0.3); p.head.yaw = 0.5 * done; p.eyes.happy = t > 1.5 ? 1 : 0;
    p.tail.up = 1.0; p.tail.wave = 0.3; p.tail.phase = t * 6;
    p.fx.cup = t < 0.85 ? 0 : clamp((t - 0.85) / 0.7, 0, 1); p.fx.t = t;
  } };
  const SIG = { beanie: 'hatPull', hypno: 'hypnotize', glitch: 'glitchTp', lucky: 'coinFlip', tux: 'typing', stereo: 'dance', rusty: 'cupKnock' };
  const CLIPS = ['idle', 'walk', 'run', 'sit', 'loading', 'lieDown', 'sleep', 'wakeUp', 'leftPaw', 'rightPaw', 'bothPaws', 'spinFall', 'purrTurn', 'stretch', 'meow', 'roll'];
  const LABEL = { idle: 'Idle', walk: 'Walk', run: 'Run', sit: 'Sit', loading: 'Loading', lieDown: 'Lie down', sleep: 'Sleep', wakeUp: 'Wake up', leftPaw: 'Left paw', rightPaw: 'Right paw', bothPaws: 'Both paws', spinFall: 'Spin and fall', purrTurn: 'Purr and turn', stretch: 'Stretch', meow: 'Meow', roll: 'Roll', hatPull: 'Pull the beanie', hypnotize: 'Hypnotize', glitchTp: 'Glitch teleport', coinFlip: 'Coin flip', typing: 'Typing', dance: 'Dance', cupKnock: 'Knock the cup' };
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
    const hC = 7.6 * (1 - pose.front), hP = 7.1 * (1 - pose.back);
    const bl = 4.4 * (1 - (pose.len || 0));
    const chest = V(0, hC + breath * 0.35, bl), pelvis = V(0, hP, -bl);
    // body space -> world space
    const tumblePivot = V(0, 5, 0), rollPivot = V(0, 6, 0);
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
    ball(chest, 5.5 + breath * 0.25, S.body, 'chest');
    ball(pelvis, 5.4, S.body, 'pelvis');
    cap(chest, pelvis, 5.3, 5.2, S.body);
    if (S.belly) ball(add(chest, V(0, -1.6, 3.4)), 4.2, S.belly, 'belly', 0.6);
    if (S.stripe) {
      for (const z of [-3.5, 0, 3.5]) {
        const top = vlerp(pelvis, chest, (z + 5.5) / 11);
        cap(add(top, V(-3.6, 5.2, 0)), add(top, V(3.6, 5.2, 0)), 1.1, 1.1, S.stripe, 0.4);
      }
    }
    bones.push([W(chest), W(pelvis)]);

    // legs: FL FR BL BR (cat's left = +x when facing the viewer)
    const LL = 6;
    const attach = [V(3.2, -1.4, 1.3), V(-3.2, -1.4, 1.3), V(3.4, -1.1, -1.3), V(-3.4, -1.1, -1.3)];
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
      const up = l.l + l.r * 6 > 4;
      const col = wFar ? S.far : S.body, pc = S.paw ? (wFar ? S.pawFar || S.paw : S.paw) : (up ? S.far : col);
      cap(A, knee, front ? 2.7 : 3.2, 2.3, col, wFar ? -2 : 0);
      cap(knee, paw, 2.3, 1.9, S.paw && front ? pc : col, wFar ? -2 : 0.2);
      ball(add(paw, V(0, 0.5, 0.6)), 2.5, pc, 'paw', wFar ? -2 : 0.3);
      bones.push([W(A), W(knee)], [W(knee), W(paw)]);
    }

    // tail
    {
      const T = pose.tail;
      let p = add(pelvis, V(0, 2.2, -4.4));
      let pitch = T.up, yawT = T.side;
      const n = 10, seg = 2.75;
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
        const r1 = lerp(1.6, 0.95, i / n), r2 = lerp(1.6, 0.95, (i + 1) / n);
        const col = S.tailTip && i >= n - 2 ? S.tailTip : S.stripe && i % 3 === 1 ? S.stripe : (S.tailCol || S.body);
        cap(pts[i], pts[i + 1], r1, r2, col, -0.4);
        bones.push([W(pts[i]), W(pts[i + 1])]);
      }
    }

    // neck + head
    const H = pose.head;
    const neck = add(chest, V(0, 2.6, 2.0));
    const look = clamp(-sin(yaw) * 0.75, -0.75, 0.75) * (cos(yaw) > -0.2 ? 1 : 0.4);
    const hy = H.yaw + look;
    const hdir = v => Wv(rY(rX(rZ(v, H.roll), H.pitch), hy));
    let headC = add(neck, rY(rX(V(0, 6.8, 2.2), H.pitch), hy));
    cap(chest, neck, 4.6, 4.2, S.body);
    const R = 10.9;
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
      if (S.tag) ball(add(cN, V(0, -1.4, 5)), 1.3, S.tag, 'tag', 0.6);
      if (S.studs) for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; if (Wv(V(cos(a), 0, sin(a))).z > 0.1) ball(add(cN, V(cos(a) * 5.1, 0.4 * sin(a), sin(a) * 5.1)), 0.55, S.studs, 'stud', 0.5); }
    }
    // muzzle
    const muz = S.muzzle || S.belly;
    if (S.patch) {
      const { lat, lon, r: pr, col } = S.patch;
      if (vis(lat, lon) > -0.3) { const q = P(onHead(lat, lon, R * 0.62)); shapes.push({ k: 'ball', x: q.x, y: q.y, r: pr * K * clamp(vis(lat, lon) + 0.6, 0.4, 1), col, d: hq.d + 0.3 }); }
    }
    if (muz) {
      const lat = -0.48, lon = 0;
      if (vis(lat, lon) > -0.1) { const q = P(onHead(lat, lon, R * 0.8)); shapes.push({ k: 'ball', x: q.x, y: q.y, r: 2.9 * K, col: muz, d: hq.d + 0.4 }); }
    }
    if (!S.hat && S.ear) {
      for (const sd of [1, -1]) {
        const lon = 0.6 * sd, front = dot(norm(0.8, lon), VIEW);
        const b1 = P(onHead(0.55, lon - 0.34)), b2 = P(onHead(0.75, lon + 0.3)), tip = P(onHead(1.05, lon * 1.25, R * 1.85));
        const ec = sd === -1 && S.earR ? S.earR : S.ear;
        shapes.push({ k: 'hull', pts: [[b1.x, b1.y], [tip.x, tip.y], [b2.x, b2.y]], col: ec, d: hq.d + (front > 0.15 ? 0.25 : -0.5) });
        if (front > 0.2 && S.earIn) {
          const i1 = P(onHead(0.65, lon - 0.2, R * 1.03)), i2 = P(onHead(0.78, lon + 0.16, R * 1.03)), it = P(onHead(1.02, lon * 1.22, R * 1.6));
          shapes.push({ k: 'hull', pts: [[i1.x, i1.y], [it.x, it.y], [i2.x, i2.y]], col: S.earIn, d: hq.d + 0.27 });
        }
      }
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
    if (S.hat) {
      const hd = pose.hatDown || 0, tilt = -0.25 - hd * 0.75, latRim = 0.5 - hd * 0.5, RH = R * (0.98 + hd * 0.04);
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
      const F = pose.fx;
      if (F.vanish) { go.clearRect(0, 0, PW, PH); for (let i = 0; i < 14; i++) { go.fillStyle = ['#ff2b2b', '#2f5bff', '#2bd94f', '#ffffff'][i % 4]; const sd = (Math.floor(F.t * 30) * 7 + i * 13) % 97; go.fillRect(GX - 14 + (sd % 29), GY - 40 + ((sd * 3) % 40), 1 + (i % 3), 1); } }
      else if (F.glitch > 0.05) {
        const snap = go.getImageData(0, 0, PW, PH); go.clearRect(0, 0, PW, PH);
        const tmp = document.createElement('canvas'); tmp.width = PW; tmp.height = PH; tmp.getContext('2d').putImageData(snap, 0, 0);
        const seed = Math.floor(F.t * 24);
        for (let y = 0; y < PH; y += 3) { const r = ((seed * 31 + y * 17) % 23) / 23; const dx = r > 1 - F.glitch * 0.6 ? Math.round((r - 0.5) * 12 * F.glitch) : 0; go.drawImage(tmp, 0, y, PW, 3, dx, y, PW, 3); }
      }
      return { canvas: out, model: m };
    }
    return { draw, canvas: out, W: PW, H: PH, GX, GY };
  }
  function palette(S) {
    const list = [S.body, S.far, S.belly, S.muzzle, S.stripe, S.hat, S.hatDark, S.hatLight, S.collar, S.tag, S.studs, S.ear, S.earIn, S.earR, S.paw, S.pawFar, S.tailCol, S.tailTip, S.patch && S.patch.col, S.drool, ...(S.glasses || []), S.eyes[0], S.eyes[1], S.pupil, S.mouth, S.outline, S.inner, '#ffffff', '#ff8fc0'].filter(Boolean);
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
    const w = Math.max(1.8, 3.8 * s.sq), h = 4.4, x = s.x, y = s.y;
    if (E.open < 0.3 || (E.happy > 0.5 && style !== 'glasses')) {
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
    if (style === 'glasses') {
      const G = S.glasses;
      g.fillStyle = G[0]; g.fillRect(Math.round(x - w - 1), Math.round(y - 2.5), Math.round(w * 2 + 2), 5);
      g.fillStyle = i === 0 ? G[1] : G[2]; g.fillRect(Math.round(x - w + 0.5), Math.round(y - 1.5), Math.max(1, Math.round(w * 2 - 1)), 3);
      return;
    }
    if (style === 'closed') { g.fillStyle = S.pupil; px(g, x - w, y, Math.round(w * 2), 1); px(g, x - w, y - 1, 1, 1); return; }
    if (style === 'star') { g.fillStyle = col; px(g, x - 0.5, y - 3, 1, 2); px(g, x - 2.5, y - 1, 5, 1); px(g, x - 1.5, y, 3, 1); px(g, x - 2, y + 1, 1, 2); px(g, x + 1, y + 1, 1, 2); px(g, x - 0.5, y - 1, 1, 2); return; }
    if (style === 'round') {
      g.fillStyle = col; g.beginPath(); g.ellipse(x, y, w, h, 0, 0, TAU); g.fill();
      g.fillStyle = S.pupil; px(g, x - 1 + E.look * 1.2 * s.sq / 1.4, y - 1 + (E.lookY || 0) * 0.8, 2, 3);
      g.fillStyle = '#ffffff'; px(g, x - w * 0.5, y - h * 0.55);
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
    g.fillStyle = S.lid || S.body;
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
    if (S.mouthStyle === 'cat') { px(g, x - w, y - 1); px(g, x - w / 2, y); px(g, x, y - 1); px(g, x + w / 2, y); px(g, x + w, y - 1); if (S.tongue) { g.fillStyle = '#ff6f9f'; px(g, x - 0.5, y + 1, 2, 2); } if (S.drool) { g.fillStyle = S.drool; px(g, x + w * 0.6, y + 1, 1, 3); } return; }
    if (S.mouthStyle === 'zig') { px(g, x - w, y - 1); px(g, x - w / 2, y); px(g, x, y - 1); px(g, x + w / 2, y); px(g, x + w, y - 1); }
    else { g.fillRect(Math.round(x - w), Math.round(y), Math.round(w * 2), 1); for (let k = -1; k <= 1; k++) px(g, x + k * w * 0.7, y - 1, 1, 3); }
  }

  // effects drawn after the pixel cleanup (no outline)
  const HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'];
  const STAR = ['..#..', '.###.', '#####', '.###.', '..#..'];
  const NOTE = ['..##', '..#.#', '..#..', '###..', '###..'];
  const ZED = ['####', '..#.', '.#..', '####'];
  function stamp(g, map, x, y, col, k = 1) {
    g.fillStyle = col;
    for (let r = 0; r < map.length; r++) for (let c = 0; c < map[r].length; c++) if (map[r][c] === '#') g.fillRect(Math.round(x) + c * k, Math.round(y) + r * k, k, k);
  }

  const FONT = { M: ['10001', '11011', '10101', '10001', '10001'], E: ['111', '100', '110', '100', '111'], O: ['111', '101', '101', '101', '111'], W: ['10001', '10001', '10101', '11011', '10001'], '!': ['1', '1', '1', '0', '1'], m: ['00000', '00000', '11110', '10101', '10101'], e: ['000', '010', '101', '110', '011'], w: ['00000', '00000', '10001', '10101', '01010'] };
  const textW = s => [...s].reduce((a, c) => a + (FONT[c] ? FONT[c][0].length + 1 : 3), -1);
  function pixText(g, s, x, y, k, col) {
    g.fillStyle = col;
    for (const c of s) { const f = FONT[c]; if (!f) { x += 3 * k; continue; } f.forEach((row, r) => [...row].forEach((v, i) => { if (v === '1') g.fillRect(x + i * k, y + r * k, k, k); })); x += (f[0].length + 1) * k; }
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
    if (F.spinner) {
      const sx = hx, sy = hy - m.R * 0.55;
      for (let i = 0; i < 8; i++) {
        const a = i / 8 * TAU, on = ((Math.floor(t * 10) - i) % 8 + 8) % 8;
        g.globalAlpha = 1 - on / 9;
        g.fillStyle = '#ffffff';
        g.fillRect(Math.round(sx + cos(a) * 4), Math.round(sy + sin(a) * 4), 1, 1);
        g.fillRect(Math.round(sx + cos(a) * 5.5), Math.round(sy + sin(a) * 5.5), 1, 1);
      }
      g.globalAlpha = 1;
    }
    if (F.purr) {
      g.fillStyle = '#5a5c61';
      const k = Math.floor(t * 8) % 2;
      for (const side of [-1, 1]) for (let j = 0; j < 2; j++) {
        const x = GX + side * (16 + j * 3 + k), y0 = GY - 18;
        for (let y = 0; y < 8 - j * 2; y++) g.fillRect(x + (y === 0 || y === 7 - j * 2 ? -side : 0), y0 + y + j, 1, 1);
      }
    }
    if (F.meow) {
      const loud = F.loud == null ? 1 : F.loud, txt = loud > 0.75 ? 'MEOW!' : loud < 0.3 ? 'mew' : 'MEOW';
      const k = loud > 0.75 ? 2 : 1;
      const w = textW(txt) * k + 6, h = 5 * k + 6;
      const bx = Math.round(hx - w / 2 - 4), by = Math.round(hy - m.R - h - 8);
      g.globalAlpha = Math.min(1, F.meow * 1.5);
      g.fillStyle = '#0c0d0f'; g.fillRect(bx - 1, by - 1, w + 2, h + 2);
      g.fillStyle = '#ffffff'; g.fillRect(bx, by, w, h);
      g.fillStyle = '#0c0d0f'; g.fillRect(bx + w / 2 + 2, by + h + 2, 2, 2); g.fillRect(bx + w / 2 + 4, by + h + 5, 1, 1);
      pixText(g, txt, bx + 3, by + 3, k, '#0c0d0f');
      g.globalAlpha = 1;
    }
    const fwd2 = { x: sin(m.yaw), y: cos(m.yaw) * SE };
    if (F.rings) {
      for (let i = 0; i < 3; i++) {
        const k = (t * 0.9 + i / 3) % 1, rr = m.R + 2 + k * 16;
        g.globalAlpha = F.rings * (1 - k); g.strokeStyle = i % 2 ? '#3ee6ff' : '#ff5fb4'; g.lineWidth = 1;
        g.beginPath(); g.ellipse(Math.round(hx) + 0.5, Math.round(hy) + 0.5, rr, rr * 0.8, 0, 0, TAU); g.stroke();
      }
      g.globalAlpha = 1;
    }
    if (F.coin >= 0) {
      const c = F.coin, cx = GX + fwd2.x * 8 - 6, cy = GY - 32 - sin(c * PI) * 30, w = max(1, abs(cos(t * 18)) * 4.5);
      g.fillStyle = '#7a5a00'; g.fillRect(Math.round(cx - w) - 1, Math.round(cy) - 4, Math.round(w * 2) + 2, 8);
      g.fillStyle = '#ffd422'; g.fillRect(Math.round(cx - w), Math.round(cy) - 3, Math.round(w * 2), 6);
      if (w > 2) { g.fillStyle = '#fff4a8'; g.fillRect(Math.round(cx - w + 1), Math.round(cy) - 2, 1, 2); }
    }
    if (F.laptop) {
      const lx = Math.round(GX + fwd2.x * 16 - 9), ly = Math.round(GY + fwd2.y * 16 + 3);
      g.fillStyle = '#0c0d0f'; g.fillRect(lx - 1, ly - 9, 20, 14);
      g.fillStyle = '#8d8f96'; g.fillRect(lx, ly - 8, 18, 9);
      g.fillStyle = '#16171b'; g.fillRect(lx + 1, ly - 7, 16, 7);
      for (let i = 0; i < 3; i++) { const w = 3 + ((Math.floor(t * 6) + i * 3) % 6) * 2; g.fillStyle = i % 2 ? '#3ee6ff' : '#2bd94f'; g.fillRect(lx + 2, ly - 6 + i * 2, w, 1); }
      g.fillStyle = '#b9b9b4'; g.fillRect(lx - 1, ly + 1, 20, 2); g.fillStyle = '#0c0d0f'; g.fillRect(lx - 1, ly + 3, 20, 1);
    }
    if (F.notes) for (let i = 0; i < 3; i++) {
      const k = (t * 0.8 + i / 3) % 1;
      g.globalAlpha = k < 0.2 ? k / 0.2 : 1 - (k - 0.2) / 0.8;
      stamp(g, NOTE, hx + (i - 1) * 12 + sin(k * 6 + i) * 2, hy - 12 - k * 16, ['#3ee6ff', '#ff3b3b', '#ffe14a'][i]);
    }
    g.globalAlpha = 1;
    if (F.cup >= 0) {
      const c = F.cup, side = cos(m.yaw) >= 0 ? -1 : 1;
      const bx = GX + fwd2.x * 13 + side * 9, by = GY + fwd2.y * 13 - 2;
      const x = bx + side * c * 12, y = by + min(10, c * c * 26 - c * 8), ang = min(1, c * 1.4) * 1.57 * side;
      g.save(); g.translate(Math.round(x), Math.round(y)); g.rotate(ang);
      g.fillStyle = '#0c0d0f'; g.fillRect(-4, -10, 9, 11); g.fillStyle = '#f4f4f0'; g.fillRect(-3, -9, 7, 9);
      g.fillStyle = '#2f7bff'; g.fillRect(-3, -6, 7, 2); g.fillStyle = '#0c0d0f'; g.fillRect(4, -7, 2, 4);
      g.restore();
      if (c > 0.6) { g.fillStyle = '#7ec8ff'; for (let i = 0; i < 4; i++) g.fillRect(Math.round(x + side * (i * 3 + 4)), Math.round(by + 12 + (i % 2)), 2, 1); }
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

  window.WCRig = { SIG, rest, make, mix, set, sample, CLIPS, LABEL, C, SKINS, renderer, build, yawFor, DIRS, PW, PH, GX, GY, TAU };
})();
// GPT sprite sheets for the launch cats (Beanie, Rusty, Glitch).
// Wraps WCRig so the rest of the page keeps working: sample()/mix() tag the pose with its clip and time,
// and renderer().draw() paints the matching sheet frame instead of the rig when the cat has a sheet.
(function () {
  const R = window.WCRig;
  const K = 2.5;                                   // sheet px per rig px
  const CW = Math.round(R.PW * K), CH = Math.round(R.PH * K);
  const AXR = R.GX * K, AYR = R.GY * K;
  const CS = document.currentScript;
  const BASE = (CS && CS.dataset.art) || (CS && CS.src ? new URL('art/', CS.src).href : 'art/');
  const S = { pack: null, img: {} };
  // phones get a half-size pack: iPhone Safari runs out of image memory with the full sheets of three cats
  const MOBILE = (window.matchMedia && matchMedia('(pointer: coarse)').matches) || innerWidth < 700;
  const MAP = { loading: 'sit', stretch: 'wakeUp', rightPaw: 'leftPaw' };
  fetch(BASE + (MOBILE ? 'pack-m.json?v=4' : 'pack.json?v=4')).then(r => r.json()).then(p => {
    S.pack = p;
    // sheets come in parts of a few rows: iPhone Safari shrinks very large images when it decodes them
    for (const c of p.cats) {
      const files = c.parts || [c.sheet], ims = []; let left = files.length;
      files.forEach((f, i) => { const im = new Image(); im.onload = () => { ims[i] = im; if (--left === 0) { S.img[c.id] = ims; dispatchEvent(new Event('wcsheets')); } }; im.src = BASE + f; });
    }
  }).catch(() => {});

  const sample0 = R.sample, mix0 = R.mix;
  const tag = (p, clip, t) => { Object.defineProperty(p, '_clip', { value: clip, enumerable: false, writable: true, configurable: true }); Object.defineProperty(p, '_t', { value: t, enumerable: false, writable: true, configurable: true }); return p; };
  R.sample = function (clip, t) { return tag(sample0(clip, t), clip, t); };
  R.mix = function (a, b, k) { const s = k < 0.5 ? a : b; return tag(mix0(a, b, k), s._clip, s._t); };
  R.hasSheet = skin => !!S.img[skin];

  function dirIndex(yaw) {
    let best = 0, bd = 9;
    R.DIRS.forEach(([, y], i) => { const d = Math.abs(Math.atan2(Math.sin(yaw - y), Math.cos(yaw - y))); if (d < bd) { bd = d; best = i; } });
    return best;
  }
  const renderer0 = R.renderer;
  R.renderer = function () {
    const rig = renderer0();
    const out = document.createElement('canvas'); out.width = CW; out.height = CH; out._k = K;
    const g = out.getContext('2d');
    function draw(pose, skin, dir, opt) {
      const im = S.img[skin], P = S.pack;
      if (!im || !P || !pose || !pose._clip) return rig.draw(pose, skin, dir, opt);
      let name = MAP[pose._clip] || pose._clip;
      if (name === R.SIG[skin]) name = 'signature';
      const cl = P.clips[name] || P.clips.idle;
      const C = R.C[pose._clip] || R.C.idle, dur = C.dur || 1, n = cl.frames;
      let f = Math.floor((pose._t / dur) * n + 1e-6);
      f = C.loop || cl.loop ? ((f % n) + n) % n : Math.max(0, Math.min(n - 1, f));
      const di = dirIndex(dir);
      let row = cl.row, flip = false;
      if (cl.dirs === 8) row += di; else flip = di >= 5;           // NW, W, SW face left
      if (pose._clip === 'rightPaw') flip = !flip;
      const fw = P.frameW, fh = P.frameH, [ax, ay] = P.anchor;
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH);
      g.imageSmoothingEnabled = false;
      if (flip) { g.translate(CW, 0); g.scale(-1, 1); }
      const pr = P.partRows && im.length > 1 ? P.partRows : 1e9, part = im[Math.floor(row / pr)] || im[0];
      const sc = P.scale || 1;
      g.imageSmoothingEnabled = sc > 1;
      g.drawImage(part, f * fw, (row % pr) * fh, fw, fh, Math.round(AXR - ax * sc), Math.round(AYR - ay * sc), fw * sc, fh * sc);
      g.setTransform(1, 0, 0, 1, 0, 0);
      if (pose.fx && pose.fx.spinner) {          // non-blocking "loading" spinner above the head
        const t = pose.fx.t || 0, cx = CW / 2, cy = AYR - 150;
        for (let i = 0; i < 8; i++) { const a = t * 6 + i * Math.PI / 4; g.fillStyle = `rgba(30,30,30,${0.25 + 0.75 * i / 8})`; g.fillRect(Math.round(cx + Math.cos(a) * 12) - 3, Math.round(cy + Math.sin(a) * 12) - 3, 6, 6); }
      }
      return { canvas: out, model: { bones: [] } };
    }
    return { draw };
  };
})();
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
