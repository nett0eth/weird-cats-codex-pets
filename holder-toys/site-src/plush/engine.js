// Dots-style motion rig for the felt Weird Cats: pose math, actions, layer mounting, springs, pendulums, fx.
// Used by cats.html (interactive) and bake.html (renders Codex pet spritesheets).
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = t => ((ax * t + bx) * t + cx) * t, sy = t => ((ay * t + by) * t + cy) * t, dx = t => (3 * ax * t + 2 * bx) * t + cx;
  return x => { x = clamp(x); if (x === 0 || x === 1) return x; let t = x;
    for (let i = 0; i < 8; i++) { const e = sx(t) - x; if (Math.abs(e) < 1e-6) break; const d = dx(t); if (Math.abs(d) < 1e-6) break; t -= e / d; }
    return sy(t); };
}
const track = (p, keys, ease) => { p = clamp(p); if (p <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) { const [a0, v0] = keys[i - 1], [a1, v1] = keys[i]; if (p <= a1) return lerp(v0, v1, ease((p - a0) / (a1 - a0))); }
  return keys[keys.length - 1][1]; };
const easeOut = bezier(.18, 1, .32, 1), easeInOut = bezier(.42, 0, .58, 1), easeSnap = bezier(.2, .8, .2, 1),
      easeSoft = bezier(.22, .61, .36, 1), easeLook = bezier(.37, 0, .2, 1), easeSquint = bezier(.22, .95, .26, 1);

const BULB = `<svg viewBox="0 0 40 56" aria-hidden="true"><defs><radialGradient id="bulbOn" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#fffbe0"/><stop offset=".45" stop-color="#ffd35a"/><stop offset="1" stop-color="#ff8a1e"/></radialGradient><radialGradient id="bulbOff" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#f4f1ea"/><stop offset="1" stop-color="#b9b4aa"/></radialGradient></defs><path d="M20 2C9.5 2 3 10 3 19c0 7 4.6 10.8 7.8 15.6L12 40h16l1.2-5.4C32.4 29.8 37 26 37 19 37 10 30.5 2 20 2Z" fill="url(#bulbOff)"/><path class="glass-on" d="M20 2C9.5 2 3 10 3 19c0 7 4.6 10.8 7.8 15.6L12 40h16l1.2-5.4C32.4 29.8 37 26 37 19 37 10 30.5 2 20 2Z" fill="url(#bulbOn)"/><path class="filament" d="M15 34 16 24q2-4 4 1 2-5 4-1l1 10" fill="none" stroke="#fff6c4" stroke-width="1.6" stroke-linecap="round"/><ellipse cx="13" cy="13" rx="3" ry="5" fill="#fff" opacity=".55" transform="rotate(25 13 13)"/><rect x="12" y="40" width="16" height="4" rx="1" fill="#a7a7ab"/><rect x="12.5" y="44" width="15" height="4" rx="1" fill="#8b8b90"/><rect x="15" y="48" width="10" height="5" rx="2.5" fill="#5d5d62"/></svg>`;

// pose slots: body, eyeL, eyeR, and pupils clL/clR that travel further than the eyes (fake depth)
const PARTS = ['body', 'eyeL', 'eyeR', 'clL', 'clR'];
const part = () => ({ x: 0, y: 0, rotate: 0, sx: 1, sy: 1, opacity: 1 });
const rest = () => ({ body: part(), eyeL: part(), eyeR: part(), clL: part(), clR: part(), shadow: { opacity: .32, sx: 1, sy: 1, y: 0 } });
const mixPose = (a, b, t) => { const o = rest();
  for (const k of PARTS) for (const f in o[k]) o[k][f] = lerp(a[k][f], b[k][f], t);
  for (const f in o.shadow) o.shadow[f] = lerp(a.shadow[f], b.shadow[f], t); return o; };
const clonePose = p => mixPose(p, p, 0);
const FACE = ['eyeL', 'eyeR', 'clL', 'clR'];
const shiftFace = (p, dx, dy) => { for (const k of FACE) { p[k].x += dx; p[k].y += dy; } };
const eyesScaleY = (p, s) => { for (const k of FACE) p[k].sy = s; };
const eyesScale = (p, s) => { for (const k of FACE) { p[k].sx *= s; p[k].sy *= s; } };
const pupils = (p, dx, dy) => { for (const k of ['clL', 'clR']) { p[k].x += dx; p[k].y += dy; } };

// fx positions come from each cat's anchors (T = top of the head, R = right edge, in rig units)
const ACTIONS = {
  idea: { ms: 1800, fresh: true, fx: ({ T, R }) => [{ html: BULB, cls: 'bulb', delay: 80, dur: 1700, x: R + 4, y: T + 4, pop: true }], run(p, m) {
    const t = this.t, e = easeOut;
    p.body.y = track(t, [[0,0],[.12,1.2*m],[.3,-3.6*m],[.55,-1.2*m],[.8,-.4*m],[1,0]], e);
    p.body.sy = track(t, [[0,1],[.12,.93],[.3,1.04],[.55,.99],[1,1]], e);
    p.body.sx = track(t, [[0,1],[.12,1.06],[.3,.97],[.55,1.01],[1,1]], e);
    p.body.rotate = track(t, [[0,0],[.3,-2],[.6,1],[1,0]], e);
    eyesScale(p, track(t, [[0,1],[.2,1.14],[.7,1.1],[1,1]], e));
    const glance = track(t, [[0,0],[.18,1],[.78,1],[1,0]], e);           // look up at the bulb
    shiftFace(p, .9 * m * glance, -.8 * m * glance); pupils(p, .4 * m * glance, -.3 * m * glance);
    p.shadow.sx = track(t, [[0,1],[.12,1.1],[.3,.8],[.55,.95],[1,1]], e); } },
  thinking: { ms: 3000, fresh: true, fx: ({ T }) => [{ html: '<i></i><i></i><i></i>', cls: 'think', delay: 120, dur: 2780, x: 0, y: T - 6, dots: true }], run(p, m) {
    const t = this.t, look = track(t, [[0,0],[.12,1],[.88,1],[1,0]], easeInOut);
    shiftFace(p, 0, -1.1 * m * look); pupils(p, 0, -.5 * m * look);   // look up at the dots
    p.body.rotate = look * 3 + Math.sin(t * Math.PI * 4) * .8 * look;
    p.body.y = -.6 * m * look; } },
  hop: { ms: 720, run(p, m) { const e = easeOut, b = p.body;
    b.rotate = track(this.t, [[0,0],[.28,-4],[.52,3],[.76,-1.5],[1,0]], e);
    b.y = track(this.t, [[0,0],[.28,-4.4*m],[.52,.3*m],[.76,-1.4*m],[1,0]], e);
    b.sx = track(this.t, [[0,1],[.28,1.04],[.52,1.03],[.76,1.01],[1,1]], e);
    b.sy = track(this.t, [[0,1],[.28,.98],[.52,.96],[.76,1.01],[1,1]], e);
    p.shadow.sx = track(this.t, [[0,1],[.28,.78],[.52,1.1],[.76,.9],[1,1]], e); } },
  nod: { ms: 760, run(p, m) { const e = easeSoft;
    shiftFace(p, 0, track(this.t, [[0,0],[.3,.42*m],[.6,-.28*m],[1,0]], e));
    p.body.y = track(this.t, [[0,0],[.3,1.3*m],[.6,-.88*m],[1,0]], e);
    p.body.sx = track(this.t, [[0,1],[.3,1.09],[.6,1.035],[1,1]], e);
    p.body.sy = track(this.t, [[0,1],[.3,.87],[.6,1.032],[1,1]], e); } },
  agree: { ms: 1320, run(p, m) { const e = easeSoft;
    shiftFace(p, 0, track(this.t, [[0,0],[.18,.68*m],[.34,-.5*m],[.52,.68*m],[.7,-.5*m],[1,0]], e));
    p.body.y = track(this.t, [[0,0],[.18,2*m],[.34,-.8*m],[.52,2*m],[.7,-.6*m],[1,0]], e); } },
  disagree: { ms: 920, run(p, m) { const e = easeInOut;
    p.body.x = track(this.t, [[0,0],[.18,-1.45*m],[.38,1.25*m],[.58,-.82*m],[.78,.42*m],[1,0]], e);
    shiftFace(p, track(this.t, [[0,0],[.18,-.36*m],[.38,.32*m],[.58,-.22*m],[.78,.12*m],[1,0]], e), 0); } },
  wave: { ms: 960, run(p, m) { const e = easeInOut;
    p.body.rotate = track(this.t, [[0,0],[.16,-12],[.36,9.8],[.56,-6.8],[.76,3.4],[1,0]], e);
    p.body.y = track(this.t, [[0,0],[.26,-1.36*m],[.56,-.82*m],[.78,-.3*m],[1,0]], e); } },
  'read-below': { ms: 4000, run(p, m) { const e = easeLook;
    shiftFace(p, track(this.t, [[0,0],[.12,0],[.28,1.15*m],[.52,-.35*m],[.78,1.05*m],[.92,.25*m],[1,0]], e),
                 track(this.t, [[0,0],[.12,0],[.28,.38*m],[.52,.52*m],[.78,.44*m],[.92,.14*m],[1,0]], e));
    p.body.y = track(this.t, [[0,0],[.16,2*m],[.82,2*m],[1,0]], easeInOut); } },
  sparkle: { ms: 1060, fx: ({ T, R }) => [{ html: '✨', delay: 140, dur: 700, x: -(R - 1), y: T + 1, dir: -1 }, { html: '✨', delay: 240, dur: 660, x: R - 2, y: T - 1, dir: 1, scale: .75 }], run(p, m) {
    eyesScaleY(p, track(this.t, [[0,1],[.14,.22],[.72,.22],[.88,1.04],[1,1]], easeSquint));
    p.body.rotate = track(this.t, [[0,0],[.2,-8],[.66,-7],[.84,2],[1,0]], easeInOut);
    p.body.y = track(this.t, [[0,0],[.2,-1.08*m],[.66,-.82*m],[.86,.28*m],[1,0]], easeInOut); } },
  vibe: { ms: 1720, fx: ({ T, R }) => [['♪',120,-1,-R,T+5],['♫',360,1,R,T+2],['♪',620,-1,-(R-8),T-4],['♬',820,1,R-8,T-1]].map(([h,d,dir,x,y]) => ({ html: h, delay: d, dur: 900, dir, x, y, faint: true })), run(p, m) {
    const e = bezier(.28, 0, .2, 1);
    p.body.rotate = track(this.t, [[0,0],[.14,-7.2],[.31,6.4],[.48,-6],[.66,5.1],[.82,-2.6],[1,0]], e);
    p.body.y = track(this.t, [[0,0],[.14,.58*m],[.31,-1.38*m],[.48,.42*m],[.66,-1.08*m],[.82,-.22*m],[1,0]], e);
    eyesScaleY(p, track(this.t, [[0,1],[.1,.22],[.78,.2],[.9,1.04],[1,1]], easeInOut)); } },
  nani: { ms: 1320, fx: ({ T, R }) => [{ html: '❓', delay: 0, dur: 1080, x: R - 1, y: T + 1, dir: 1 }, { html: '❗', delay: 80, dur: 1080, x: R + 5, y: T - 3, dir: 1 }], run(p, m) {
    const k = track(this.t, [[0,0],[.24,1],[.68,1],[1,0]], easeInOut);
    p.body.rotate = 5 * k; p.body.sx = p.body.sy = lerp(1, .94, k); p.body.x = 1.45 * m * k; p.body.y = .72 * m * k; shiftFace(p, .22 * m * k, -m * k); } },
};
const NOTES = {
  aura: 'The RGB aura is its own layer behind the head and trails it by about 0.1 s, so it smears on every move.',
  glasses: 'The glasses move as one piece and never blink; on a blink they give a small lift instead.',
  hat: 'The beanie is its own layer on a spring, so it lags and wobbles after every move.',
  dangle: 'The hanging piece is a pendulum pinned at its top: it swings when the head moves and keeps hanging down when it tilts.',
  pupil: 'The pupils travel further than the eyes when they follow the cursor, which gives the depth.',
};

// ---------- mascot ----------
const root = document.getElementById('mascot');
const M = 2.8;                                  // motion scale of a 56-unit Dot
const unit = () => root.clientWidth / 56;
let els = {}, meta = null, anchors = { T: -23, R: 23 }, shadowEl, fxEl;
let action = null, fromPose = rest(), blinkAt = null, nextBlink = 0, floatStart = 0;
let pointer = null, press = 1, pressTarget = 1;
let look = { ex: 0, ey: 0, cx: 0, cy: 0, br: 0, bx: 0, by: 0 }, lookTarget = { ...look };
let aura = { x: 0, y: 0, rotate: 0, sx: 1, sy: 1 };
let hat = { r: 0, vr: 0, y: 0, vy: 0 };
let dangles = [];                               // pendulums hanging from the head (bell, drool, rainbow)
let sparks = [];
const SLOT = { eyeL: 'eyeL', eyeR: 'eyeR', pupilL: 'clL', pupilR: 'clR' };

async function mount(id) {
  meta = await (await fetch(`${id}/meta.json`, { cache: 'no-store' })).json();
  anchors = { T: meta.anchors.top, R: meta.anchors.right };
  root.replaceChildren(); sparks = []; action = null; dangles = [];
  shadowEl = Object.assign(document.createElement('div'), { className: 'shadow' }); root.append(shadowEl);
  const img = l => { const i = new Image(); i.src = `${id}/${l.file}`; i.alt = ''; i.style.transformOrigin = `${l.origin[0]}% ${l.origin[1]}%`; return i; };
  const wrap = () => Object.assign(document.createElement('div'), { className: 'rig' });
  els = { body: wrap() };
  for (const l of meta.layers) {
    if (l.role === 'aura') { els.auraWrap = wrap(); els.auraWrap.append(img(l)); root.append(els.auraWrap); }
  }
  root.append(els.body);
  for (const l of meta.layers) {
    if (l.role === 'base') els.body.append(img(l));
    else if (l.role === 'eye' || l.role === 'pupil') { const i = img(l); if (l.noblink) i.dataset.noblink = '1'; els[SLOT[l.id]] = i; els.body.append(i); }
    else if (l.role === 'glasses') { els.glasses = img(l); els.body.append(els.glasses); }
    else if (l.role === 'dangle') { const i = img(l); els.body.append(i);
      dangles.push({ el: i, length: Math.max(l.length, 3), drop: (l.origin[1] - 62) / 100 * 56, th: 0, w: 0, px: null, pv: 0 }); }
    else if (l.role === 'hat') { els.hatWrap = wrap(); els.hat = img(l); els.hatWrap.append(els.hat); root.append(els.hatWrap); }
  }
  fxEl = Object.assign(document.createElement('div'), { className: 'fx' }); root.append(fxEl);
  const roles = new Set(meta.layers.map(l => l.role));
  const note = document.getElementById('note');
  if (note) note.textContent = ['Idle: slow float, a look-around every 12 s and random blinks.', ...Object.keys(NOTES).filter(r => roles.has(r)).map(r => NOTES[r])].join(' ');
  updateLookTarget();
}

function idlePose(now) {
  const p = rest(), m = M, bob = (1 - Math.cos(((now - floatStart) % 2800) / 2800 * Math.PI * 2)) / 2, q = ((now - floatStart) % 12000) / 12000;
  const lx = track(q, [[0,0],[.16,0],[.28,-1.2*m],[.44,-1.2*m],[.5,0],[.66,0],[.78,1.2*m],[.94,1.2*m],[1,0]], easeLook);
  const ly = track(q, [[0,0],[.16,0],[.28,-.5*m],[.44,-.5*m],[.5,0],[.66,0],[.78,-.5*m],[.94,-.5*m],[1,0]], easeLook);
  p.body.y = lerp(0, -3 * m, bob); p.body.rotate = lx / (1.2 * m) * 1.8; shiftFace(p, lx, ly);
  const h = clamp(-p.body.y / (3 * m)); p.shadow.opacity = lerp(.42, .18, h); p.shadow.sx = lerp(1, .94, h);
  return p;
}
const blinkCurve = ms => track(clamp(ms / 220), [[0,1],[.32,.12],[.48,.12],[1,1]], bezier(.32, 0, .2, 1));
function updateLookTarget() {
  const r = root.getBoundingClientRect(), z = { ex: 0, ey: 0, cx: 0, cy: 0, br: 0, bx: 0, by: 0 };
  if (!pointer) { lookTarget = z; return; }
  const dx = pointer.x - (r.left + r.width / 2), dy = pointer.y - (r.top + r.height / 2);
  const gx = pointer.x < r.left ? r.left - pointer.x : Math.max(pointer.x - r.right, 0), gy = pointer.y < r.top ? r.top - pointer.y : Math.max(pointer.y - r.bottom, 0);
  const engage = 1 - clamp(Math.hypot(gx, gy) / 260); if (engage <= 0) { lookTarget = z; return; }
  const d = Math.hypot(dx, dy) || 1, sat = (v, s) => Math.tanh(v / Math.max(s * .45, 1)) * .42 * engage * M;
  const ex = sat(dx, r.width) * 2, eyR = sat(dy, r.height), ey = eyR > 0 ? eyR * 1.5 : eyR;
  lookTarget = { ex, ey, cx: ex + sat(dx, r.width) * 1.6, cy: ey + ey * .8, br: dx / d * engage, bx: dx / d * .25 * M * engage, by: dy / d * .25 * M * engage };
}
const tf = (s, u) => `translate(${(s.x * u).toFixed(2)}px, ${(s.y * u).toFixed(2)}px) rotate(${s.rotate.toFixed(3)}deg) scale(${s.sx.toFixed(3)}, ${s.sy.toFixed(3)})`;
function apply(p, blinkS, dt) {
  const u = unit();
  for (const k of PARTS) { const s = p[k], el = els[k]; if (!el) continue;
    const q = k === 'body' || el.dataset.noblink ? s : { ...s, sy: s.sy * blinkS };      // void eyes (Drip, Phantom) never blink
    el.style.opacity = s.opacity.toFixed(3); el.style.transform = tf(q, u); }
  if (els.glasses) {                              // one rigid piece: follows the gaze at 60 %, lifts when the others would blink
    const g = { x: (p.eyeL.x + p.eyeR.x) / 2 * .6, y: (p.eyeL.y + p.eyeR.y) / 2 * .6 - (1 - blinkS) * 1.3, rotate: 0, sx: 1, sy: 1 };
    els.glasses.style.transform = tf(g, u);
  }
  if (els.auraWrap) {                             // aura trails the head
    const k = 1 - Math.exp(-dt / 110);
    for (const f of ['x', 'y', 'rotate', 'sx', 'sy']) aura[f] = lerp(aura[f], p.body[f], k);
    els.auraWrap.style.transform = tf(aura, u);
  }
  if (els.hatWrap) {                              // beanie on a spring: lags the head's rotation and bounce
    els.hatWrap.style.transform = tf(p.body, u);
    const h = Math.min(dt, 40) / 1000, K = 260, C = 11;
    hat.vr += (K * (p.body.rotate - hat.r) - C * hat.vr) * h; hat.r += hat.vr * h;
    hat.vy += (K * (p.body.y - hat.y) - C * hat.vy) * h; hat.y += hat.vy * h;
    els.hat.style.transform = `translateY(${((hat.y - p.body.y) * .6 * u).toFixed(2)}px) rotate(${((hat.r - p.body.rotate) * 1.4).toFixed(3)}deg)`;
  }
  for (const d of dangles) {                     // gravity pendulum driven by its pivot's sideways acceleration
    const h = Math.min(dt, 40) / 1000, rad = p.body.rotate * Math.PI / 180;
    const px = p.body.x - Math.sin(rad) * d.drop;              // pivot sits below the body's own pivot, so head tilts swing it
    if (d.px === null) d.px = px;
    const v = (px - d.px) / h, a = (v - d.pv) / h; d.px = px; d.pv = v;
    d.w += (-60 * d.th - 1.8 * d.w - a / d.length * 57.3 * .35) * h; d.th += d.w * h;
    d.th = Math.max(-35, Math.min(35, d.th));
    d.el.style.transform = `rotate(${(d.th - p.body.rotate * .85).toFixed(3)}deg)`;   // keeps hanging down while the head tilts
  }
  shadowEl.style.opacity = p.shadow.opacity.toFixed(3);
  shadowEl.style.transform = `translateX(-50%) translateY(${(p.shadow.y * u).toFixed(2)}px) scale(${p.shadow.sx.toFixed(3)}, ${p.shadow.sy.toFixed(3)})`;
}
function spawnFx(list, now) {
  for (const f of list) { const el = document.createElement('span'); el.innerHTML = f.html; if (f.cls) el.className = f.cls; el.style.opacity = 0; fxEl.append(el);
    sparks.push({ ...f, el, start: now + (f.delay || 0), dir: f.dir || 1, scale: f.scale || 1, dots: f.dots ? [...el.querySelectorAll('i')] : null }); }
}
function tickFx(now) {
  const u = unit();
  for (let i = sparks.length - 1; i >= 0; i--) { const f = sparks[i]; if (now < f.start) continue;
    const t = clamp((now - f.start) / f.dur);
    let op = Math.min(easeOut(clamp(t / .18)), easeInOut(clamp((1 - t) / .25))), x = f.x, y = f.y, rot = 0, sc = f.scale;
    if (f.pop) {                                  // pops in unlit, flickers on, then glows with a soft pulse
      sc *= track(t, [[0,.3],[.1,1.18],[.18,.96],[.24,1],[1,1]], easeOut); y -= easeOut(t) * 1.5; rot = Math.sin(t * Math.PI * 3) * 5 * (1 - t);
      const on = track(t, [[0,0],[.2,0],[.23,1],[.26,.2],[.3,1],[.33,.45],[.38,1],[1,1]], x => x) * (.9 + .1 * Math.sin(t * Math.PI * 9));
      f.el.style.setProperty('--on', on.toFixed(3)); }
    else if (f.dots) { sc *= track(t, [[0,.6],[.08,1.05],[.14,1],[1,1]], easeOut);
      f.dots.forEach((d, j) => { const ph = ((now - f.start) / 520 - j * .18) % 1, b = Math.max(0, Math.sin(ph * Math.PI * 2));
        d.style.transform = `translateY(${(-b * 5).toFixed(2)}px)`; d.style.opacity = (.3 + b * .7).toFixed(2); }); }
    else { x += f.dir * easeOut(t) * 2; y -= easeOut(t) * 3; rot = f.dir * lerp(-4, 6, t); sc *= .88 + Math.sin(t * Math.PI) * .14; if (f.faint) op *= .55; }
    f.el.style.opacity = op.toFixed(3);
    f.el.style.transform = `translate(-50%,-50%) translate(${(x * u).toFixed(1)}px, ${(y * u).toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(3)})`;
    if (t >= 1) { f.el.remove(); sparks.splice(i, 1); } }
}

let offset = 0, paused = false;
const clock = () => performance.now() + offset;
let last = clock();
function frame(now) {
  const dt = Math.max(now - last, 1); last = now;
  if (!meta) return;
  let pose;
  if (action) { const def = ACTIONS[action.name], el = now - action.start; def.t = clamp(el / def.ms); const tgt = rest(); def.run(tgt, M);
    pose = mixPose(action.from, tgt, easeOut(clamp(el / 120))); if (def.t >= 1) { action = null; floatStart = now; } }
  else pose = idlePose(now);
  fromPose = clonePose(pose);
  let blinkS = 1;
  if (blinkAt === null && now >= nextBlink) blinkAt = now;
  if (blinkAt !== null) { blinkS = blinkCurve(now - blinkAt); if (now - blinkAt >= 220) { blinkAt = null; nextBlink = now + 4000 * lerp(.75, 1.35, Math.random()); } }
  const kE = 1 - Math.exp(-dt / 190), kB = 1 - Math.exp(-dt / 180);
  for (const f of ['ex', 'ey', 'cx', 'cy']) look[f] = lerp(look[f], lookTarget[f], kE);
  for (const f of ['br', 'bx', 'by']) look[f] = lerp(look[f], lookTarget[f], kB);
  press = lerp(press, pressTarget, 1 - Math.exp(-dt / 100));
  pose.body.x += look.bx; pose.body.y += look.by; pose.body.rotate += look.br; pose.body.sx *= press; pose.body.sy *= press;
  for (const k of ['eyeL', 'eyeR']) { pose[k].x += look.ex; pose[k].y += look.ey; }
  for (const k of ['clL', 'clR']) { pose[k].x += look.cx; pose[k].y += look.cy; }
  apply(pose, blinkS, dt); tickFx(now);
}
function loop() { if (!paused) frame(clock()); requestAnimationFrame(loop); }
function play(name) { const now = clock(), def = ACTIONS[name]; action = { name, start: now, from: clonePose(fromPose) }; if (def.fx) spawnFx(def.fx(anchors), now); }
// step(ms) pauses the live loop and advances the clock by hand (the browser pane pauses rAF while hidden)
const step = ms => { paused = true; for (let t = 0; t < ms; t += 1000 / 60) { offset += 1000 / 60; frame(clock()); } };
const resume = () => { offset = 0; last = clock(); paused = false; };
