// Weird Cats District — engine v0.
// Flat concept art + authored walk polygons + y-sorted sprites + occluders
// cut from the same art. Point-and-click first, keyboard and touch as equals.
// Every character is a real Codex Pet: the one you drive moves using its
// own 16-way look frames; the others sit on the spots the concept art marked
// with black cat silhouettes, and a few stroll along short routes.

import { NavGrid, pointInPoly } from './nav.js';
import { ANCHOR_X, ANCHOR_Y, ATLAS_SCALE, CELL_H, CELL_W, DRAWN_HEAD_TURN_NUMBERS, NEUTRAL, ROWS, atlasUrl, auraColor, easeLookAngle, lookFrame, neutralThumb } from './sprites.js';
import { Effects, bbox } from './fx.js';
import { createUI } from './ui.js?v=3';
import { drawLandmarks } from './landmarks.js';
import { setupMusic, sfx } from './music.js';

const PET_SCALE = 0.26;          // atlas cell → map pixels
const WALK_SPEED = 92;           // map px / s
const RUN_SPEED = 150;
const STROLL_SPEED = 34;
const STEP_LENGTH = 24;          // map px per gentle footfall
const TALK_RADIUS = 46;
const NOTICE_RADIUS = 96;
const DRAWN_LOOK_SPEED = 8; // radians/second for newly drawn head turns
const DRAWN_GESTURE_SLOWDOWN = 1.25;
const FAST_TRAVEL_DISTANCE = 700;
const MET_KEY = 'weird-cats-district:met';
const EXPLORER_KEY = 'weird-cats-district:explorer';
const ACHIEVEMENT_SHOWN_KEY = 'weird-cats-district:achievement-shown';
const RUN_START_KEY = 'weird-cats-district:run-start';
const RUN_DURATION_KEY = 'weird-cats-district:run-duration';

const canvas = document.querySelector('#world');
const ctx = canvas.getContext('2d');
const params = new URLSearchParams(location.search);

// Images are decoded up front (decode()), so the first frame a cat appears in
// never stalls while the browser decodes its atlas. decode() never settles in
// a background tab, so it gets at most 1.5 s: loading must never hang on it.
const decodeSoon = (image) => Promise.race([
  image.decode ? image.decode().catch(() => {}) : Promise.resolve(),
  new Promise((done) => setTimeout(done, 1500)),
]);
const loadImage = (src) => new Promise((resolve, reject) => {
  const image = new Image();
  image.onload = () => decodeSoon(image).then(() => resolve(image));
  image.onerror = () => reject(new Error(`Could not load ${src}`));
  image.src = src;
});
const store = {
  get(key, fallback) { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } },
  set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* private mode */ } },
};

// Loading screen: the map, then each Codex Pet, counted out of 25.
const loading = document.querySelector('#loading');
const loadingFill = document.querySelector('#loading-fill');
const loadingText = document.querySelector('#loading-text');
let loadedCats = 0;
const showProgress = (catsTotal) => {
  const share = (1 + loadedCats) / (1 + catsTotal);
  if (loadingFill) loadingFill.style.width = `${Math.round(share * 100)}%`;
  if (loadingText) loadingText.textContent = `Waking up the cats… ${String(loadedCats).padStart(2, '0')}/${catsTotal}`;
};

const world = await fetch('world.json', { cache: 'no-store' }).then((r) => r.json());
const base = await loadImage(world.base);
showProgress(world.cats.length);
const landmarkImages = Object.fromEntries(await Promise.all([
  ['openai', 'assets/openai-blossom.svg'],
  ['robinhood', 'assets/robinhood-mark-source.svg'],
  ['opensea', 'assets/opensea-mark.svg'],
].map(async ([key, path]) => [key, await loadImage(path).catch(() => null)])));
const nav = new NavGrid(world);
const fx = new Effects(world);
const met = new Set(store.get(MET_KEY, []));

const districtAt = (x, y) => world.districts.find((d) => pointInPoly(x, y, d.points))?.key ?? null;

// ---------------------------------------------------------------------------
// Entities

// A cat's `home` is its spot on the map (null while it is the explorer).
function homeFrom(data) {
  return { x: data.x, y: data.y, front: !!data.front, wander: data.wander || null, state: data.state || null };
}

const cats = world.cats.map((data) => ({
  data,
  image: null,
  aura: [180, 120, 255],
  home: homeFrom(data),
  x: data.x,
  y: data.y,
  district: districtAt(data.x, data.y),
  state: null,               // per-cat override from the card; null = follow Codex/global
  oneShot: null,             // { name, t0 }
  nextFidget: 2 + Math.random() * 6,
  noticed: false,
  walk: null,                // strolling: { path, wait, index }
  vx: 0,
  vy: 0,
  hop: 0,
}));

await Promise.all(cats.map(async (cat) => {
  cat.image = await loadImage(atlasUrl(cat.data.asset));
  cat.aura = auraColor(cat.image);
  cat.thumb = neutralThumb(cat.image);
  loadedCats++;
  showProgress(world.cats.length);
}));
loading?.classList.add('is-done');
setTimeout(() => loading?.remove(), 600);

const bySlug = (slug) => cats.find((c) => c.data.slug === slug);

const explorer = {
  cat: bySlug(store.get(EXPLORER_KEY, world.explorer)) || bySlug(world.explorer),
  x: world.spawn[0],
  y: world.spawn[1],
  vx: 0,
  vy: 0,
  moving: false,
  running: false,
  hop: 0,
  face: [0, 1],
  path: null,
  targetCat: null,
};

// The default explorer has no spot; if the visitor chose another cat last
// time, the default one takes over that cat's spot.
function adoptExplorer(cat) {
  const previous = explorer.cat;
  if (previous && previous !== cat && cat.home) {
    previous.home = cat.home;
    previous.x = cat.home.x;
    previous.y = cat.home.y;
    previous.district = districtAt(previous.x, previous.y);
    previous.walk = null;
    previous.oneShot = null;
  }
  cat.home = null;
  cat.walk = null;
  explorer.cat = cat;
  explorer.lookAngle = null;
  met.add(cat.data.slug);
  store.set(MET_KEY, [...met]);
}
if (explorer.cat.data.slug !== world.explorer) {
  const chosen = explorer.cat;
  explorer.cat = bySlug(world.explorer);
  bySlug(world.explorer).home = null;
  adoptExplorer(chosen);
} else {
  explorer.cat.home = null;
}
// The cat the visitor starts as is already part of the 25-cat collection.
met.add(explorer.cat.data.slug);
store.set(MET_KEY, [...met]);
// Time a genuine hunt in this tab, including reloads. An older collection
// resumed in a different tab has no reliable start time, so it gets no time.
let huntStartedAt = null;
let completionTime = met.size === cats.length ? store.get(RUN_DURATION_KEY, null) : null;
if (met.size < cats.length) {
  store.set(RUN_DURATION_KEY, null);
  try {
    const savedStart = Number(sessionStorage.getItem(RUN_START_KEY));
    if (savedStart > 0 && Date.now() - savedStart < 86400000) {
      huntStartedAt = savedStart;
    } else if (met.size <= 1) {
      huntStartedAt = Date.now();
      sessionStorage.setItem(RUN_START_KEY, String(huntStartedAt));
    }
  } catch { /* private mode: omit the optional time */ }
}
const npcs = () => cats.filter((c) => c !== explorer.cat);

const camera = { x: explorer.x, y: explorer.y, zoom: 3, mode: 'follow', userZoom: 0.72 };
let globalState = 'idle';
let time = 0;
let currentDistrict = null;
let hoverCat = null;
const pointer = { sx: 0, sy: 0, wx: 0, wy: 0, inside: false, down: null };
const keys = new Set();

// ---------------------------------------------------------------------------
// Camera

function viewSize() {
  return [canvas.clientWidth, canvas.clientHeight];
}

function coverZoom() {
  const [w, h] = viewSize();
  return Math.max(w / world.size[0], h / world.size[1]);
}

function followZoom() {
  const [w, h] = viewSize();
  // ~330 map px tall on desktop, ~250 wide on phones, snapped to half steps.
  // Close up it snaps to half steps (crisp pixels); zoomed out it is
  // continuous all the way to the whole-map view, set with the mouse wheel.
  const raw = Math.min(h / 330, w / 250) * camera.userZoom;
  const zoom = raw >= 2 ? Math.round(raw * 2) / 2 : raw;
  return Math.max(coverZoom(), Math.min(5, zoom));
}

// Smallest wheel factor that still means something: the whole-map zoom.
function minUserZoom() {
  const [w, h] = viewSize();
  return coverZoom() / Math.min(h / 330, w / 250);
}

function clampCamera() {
  const [w, h] = viewSize();
  const halfW = w / 2 / camera.zoom;
  const halfH = h / 2 / camera.zoom;
  const [mw, mh] = world.size;
  camera.x = mw <= halfW * 2 ? mw / 2 : Math.min(mw - halfW, Math.max(halfW, camera.x));
  camera.y = mh <= halfH * 2 ? mh / 2 : Math.min(mh - halfH, Math.max(halfH, camera.y));
}

function updateCamera(dt) {
  const targetZoom = camera.mode === 'overview' ? coverZoom() : camera.mode === 'edit' ? camera.editZoom : followZoom();
  camera.zoom += (targetZoom - camera.zoom) * Math.min(1, dt * 6);
  if (Math.abs(targetZoom - camera.zoom) < 0.002) camera.zoom = targetZoom;
  if (camera.mode === 'follow') {
    const [w, h] = viewSize();
    const deadX = Math.min(60, w / camera.zoom * 0.12);
    const deadY = Math.min(36, h / camera.zoom * 0.1);
    let tx = camera.x;
    let ty = camera.y;
    if (explorer.x - camera.x > deadX) tx = explorer.x - deadX;
    if (camera.x - explorer.x > deadX) tx = explorer.x + deadX;
    if (explorer.y - camera.y > deadY) ty = explorer.y - deadY;
    if (camera.y - explorer.y > deadY) ty = explorer.y + deadY;
    camera.x += (tx - camera.x) * Math.min(1, dt * 5);
    camera.y += (ty - camera.y) * Math.min(1, dt * 5);
  }
  clampCamera();
}

function screenToWorld(sx, sy) {
  const [w, h] = viewSize();
  return [(sx - w / 2) / camera.zoom + camera.x, (sy - h / 2) / camera.zoom + camera.y];
}

function worldToScreen(x, y) {
  const [w, h] = viewSize();
  return [(x - camera.x) * camera.zoom + w / 2, (y - camera.y) * camera.zoom + h / 2];
}

// ---------------------------------------------------------------------------
// Movement

function stateOf(cat) {
  if (cat.state) return cat.state;
  if (globalState !== 'idle') return globalState;
  return cat.home?.state || 'idle';
}

function pathLength(path, x, y) {
  let length = 0;
  for (const [px, py] of path) { length += Math.hypot(px - x, py - y); x = px; y = py; }
  return length;
}

function goTo(x, y, cat = null) {
  explorer.targetCat = cat;
  const path = nav.findPath(explorer.x, explorer.y, x, y);
  if (!path) {
    fx.click(x, y, '#ff5c7a');
    explorer.path = null;
    if (cat) arriveAt(cat);
    return;
  }
  if (pathLength(path, explorer.x, explorer.y) > FAST_TRAVEL_DISTANCE) {
    fastTravel(path[path.length - 1], cat);
    return;
  }
  explorer.path = path;
  const end = path[path.length - 1];
  fx.click(end[0], end[1], cat ? '#ff7ab6' : '#8ffcff');
}

function fastTravel([x, y], cat = null) {
  ui.flash(() => {
    explorer.x = x;
    explorer.y = y;
    explorer.path = null;
    camera.x = x;
    camera.y = y;
    camera.mode = 'follow';
    clampCamera();
    if (cat) arriveAt(cat);
  });
}

function approachPoint(cat) {
  const side = explorer.x < cat.x ? -1 : 1;
  for (const [ox, oy] of [[side * 26, 6], [-side * 26, 6], [0, 20], [side * 20, -8]]) {
    if (nav.isWalkable(cat.x + ox, cat.y + oy)) return [cat.x + ox, cat.y + oy];
  }
  return nav.nearestWalkable(cat.x, cat.y) || [cat.x, cat.y];
}

function talkTo(cat) {
  const d = Math.hypot(cat.x - explorer.x, cat.y - explorer.y);
  if (d <= TALK_RADIUS) { arriveAt(cat); return; }
  const [x, y] = approachPoint(cat);
  goTo(x, y, cat);
}

function arriveAt(cat) {
  explorer.targetCat = null;
  explorer.path = null;
  explorer.face = [cat.x - explorer.x, cat.y - explorer.y];
  cat.walk = cat.walk && { ...cat.walk, path: null, wait: 6 };
  cat.oneShot = { name: 'wave', t0: time };
  sfx.meow(cat.data.number);
  met.add(cat.data.slug);
  store.set(MET_KEY, [...met]);
  ui.openCard(cat);
  updateProgress();
}

function updateProgress() {
  const found = cats.filter((c) => met.has(c.data.slug)).length;
  ui.setProgress(found, cats.length);
  if (found === cats.length && huntStartedAt && completionTime == null) {
    completionTime = Math.round((Date.now() - huntStartedAt) / 1000);
    store.set(RUN_DURATION_KEY, completionTime);
    try { sessionStorage.removeItem(RUN_START_KEY); } catch { /* private mode */ }
  }
  if (found === cats.length && !store.get(ACHIEVEMENT_SHOWN_KEY, false)) {
    store.set(ACHIEVEMENT_SHOWN_KEY, true);
    sfx.win();
    ui.celebrate(true);
  }
}

function playAs(cat) {
  if (cat === explorer.cat) return;
  ui.flash(() => {
    const spot = [cat.x, cat.y];
    const standing = [explorer.x, explorer.y];
    // Swap places: the previous explorer takes the spot, the new one steps
    // out where you stood.
    adoptExplorer(cat);
    explorer.x = standing[0];
    explorer.y = standing[1];
    explorer.face = [spot[0] - standing[0], spot[1] - standing[1]];
    explorer.cat.oneShot = { name: 'hop', t0: time };
    store.set(EXPLORER_KEY, cat.data.slug);
    ui.closeAll();
    ui.setExplorer(cat);
    updateProgress();
  });
}

function stepAlong(body, path, speed, dt) {
  let remaining = speed * dt;
  let travelled = 0;
  let vx = 0;
  let vy = 0;
  // Carry the remaining distance through corners instead of pausing a frame.
  while (path.length && remaining > 0) {
    const [tx, ty] = path[0];
    const dx = tx - body.x;
    const dy = ty - body.y;
    const distance = Math.hypot(dx, dy);
    if (distance < 1e-6) { path.shift(); continue; }
    const step = Math.min(remaining, distance);
    vx = dx / distance * speed;
    vy = dy / distance * speed;
    body.x += dx / distance * step;
    body.y += dy / distance * step;
    travelled += step;
    remaining -= step;
    if (step === distance) { body.x = tx; body.y = ty; path.shift(); }
  }
  return [vx, vy, travelled];
}

// Distance-based footfalls, fading out at rest without an extra stationary hop.
function advanceHop(body, travelled, dt) {
  if (travelled > 0) {
    const before = body.hop;
    body.hop = (body.hop + travelled / STEP_LENGTH * Math.PI) % (Math.PI * 2);
    // A footfall happens each time the hop crosses a multiple of π.
    if (body === explorer && Math.floor(body.hop / Math.PI) !== Math.floor(before / Math.PI)) sfx.step();
  }
  const target = travelled > 0 ? 1 : 0;
  body.stepBlend = (body.stepBlend || 0) + (target - (body.stepBlend || 0)) * (1 - Math.exp(-dt * 16));
  if (!target && body.stepBlend < 0.001) { body.stepBlend = 0; body.hop = 0; }
}

function stepLift(body) {
  // One map pixel maximum; a smooth contact curve keeps the cat close to ground.
  return Math.sin(body.hop) ** 2 * (body.stepBlend || 0);
}

function updateExplorer(dt) {
  let vx = 0;
  let vy = 0;
  if (keys.has('arrowleft') || keys.has('a')) vx -= 1;
  if (keys.has('arrowright') || keys.has('d')) vx += 1;
  if (keys.has('arrowup') || keys.has('w')) vy -= 1;
  if (keys.has('arrowdown') || keys.has('s')) vy += 1;
  explorer.running = keys.has('shift');
  const speed = explorer.running ? RUN_SPEED : WALK_SPEED;
  let travelled = 0;

  // Never stand outside the walkable area (e.g. after an editor change).
  if (!nav.isWalkable(explorer.x, explorer.y)) {
    const [nx, ny] = nav.nearestWalkable(explorer.x, explorer.y) || [explorer.x, explorer.y];
    explorer.x = nx;
    explorer.y = ny;
  }

  if (vx || vy) {
    explorer.path = null;
    explorer.targetCat = null;
    const len = Math.hypot(vx, vy);
    vx = (vx / len) * speed;
    vy = (vy / len) * speed;
    const nx = explorer.x + vx * dt;
    const ny = explorer.y + vy * dt;
    const before = [explorer.x, explorer.y];
    if (nav.isWalkable(nx, ny)) { explorer.x = nx; explorer.y = ny; }
    else if (nav.isWalkable(nx, explorer.y)) explorer.x = nx;
    else if (nav.isWalkable(explorer.x, ny)) explorer.y = ny;
    travelled = Math.hypot(explorer.x - before[0], explorer.y - before[1]);
  } else if (explorer.path?.length) {
    [vx, vy, travelled] = stepAlong(explorer, explorer.path, speed, dt);
    if (!explorer.path.length) {
      explorer.path = null;
      if (explorer.targetCat) arriveAt(explorer.targetCat);
    }
  }

  explorer.moving = travelled > 0;
  if (explorer.moving) {
    explorer.vx = vx;
    explorer.vy = vy;
    explorer.face = [vx, vy];
  }
  advanceHop(explorer, travelled, dt);

  const district = world.districts.find((d) => pointInPoly(explorer.x, explorer.y, d.points));
  if (district && district !== currentDistrict) {
    currentDistrict = district;
    ui.showDistrict(district);
  }
}

// A few cats stroll between points of a short route, pausing at each one.
function updateStroll(cat, dt, nearExplorer) {
  const route = cat.home?.wander;
  if (!route || stateOf(cat) !== 'idle' || nearExplorer || cat.oneShot) {
    advanceHop(cat, 0, dt);
    return;
  }
  cat.walk ||= { path: null, wait: 2 + Math.random() * 4, index: 1 };
  const walk = cat.walk;
  if (!walk.path) {
    walk.wait -= dt;
    advanceHop(cat, 0, dt);
    if (walk.wait > 0) return;
    const [tx, ty] = route[walk.index % route.length];
    walk.index++;
    walk.path = nav.findPath(cat.x, cat.y, tx, ty);
    if (!walk.path) { walk.wait = 3; return; }
  }
  const [vx, vy, travelled] = stepAlong(cat, walk.path, STROLL_SPEED, dt);
  cat.vx = vx;
  cat.vy = vy;
  advanceHop(cat, travelled, dt);
  if (!walk.path.length) {
    walk.path = null;
    walk.wait = 3 + Math.random() * 5;
  }
}

function nearestCat(radius) {
  let best = null;
  let bestD = radius;
  for (const cat of npcs()) {
    const d = Math.hypot(cat.x - explorer.x, cat.y - explorer.y);
    if (d < bestD) { best = cat; bestD = d; }
  }
  return best;
}

function updateCats(dt) {
  for (const cat of npcs()) {
    const d = Math.hypot(cat.x - explorer.x, cat.y - explorer.y);
    const near = d < NOTICE_RADIUS;
    if (near && !cat.noticed) {
      cat.noticed = true;
      if (!cat.oneShot) cat.oneShot = { name: 'hop', t0: time };
    } else if (d > NOTICE_RADIUS * 1.6) {
      cat.noticed = false;
    }
    cat.nextFidget -= dt;
    if (cat.nextFidget <= 0) {
      cat.nextFidget = 5 + Math.random() * 8;
      if (!cat.oneShot && !cat.walk?.path && stateOf(cat) === 'idle' && !near) cat.oneShot = { name: 'idle', t0: time };
    }
    updateStroll(cat, dt, near);
  }
  for (const cat of cats) {
    if (!cat.oneShot) continue;
    const anim = ROWS[cat.oneShot.name];
    if ((time - cat.oneShot.t0) * 1000 > anim.frames * gestureMs(cat, cat.oneShot.name) + 180) cat.oneShot = null;
  }
}

function gestureMs(cat, name) {
  const anim = ROWS[name];
  return DRAWN_HEAD_TURN_NUMBERS.has(cat.data.number) && (name === 'idle' || name === 'wave')
    ? anim.ms * DRAWN_GESTURE_SLOWDOWN : anim.ms;
}

function oneShotFrame(cat) {
  if (!cat.oneShot) return null;
  const anim = ROWS[cat.oneShot.name];
  const i = Math.floor(((time - cat.oneShot.t0) * 1000) / gestureMs(cat, cat.oneShot.name));
  return i < anim.frames ? { row: anim.row, col: i } : null;
}

function attentiveLook(body, dx, dy) {
  const pet = body.cat || body;
  if (!DRAWN_HEAD_TURN_NUMBERS.has(pet.data.number)) return lookFrame(dx, dy, pet.data.slug);
  const target = Math.atan2(dx, -dy);
  const sinceLastLook = time - (body.lookTime ?? time);
  if (body.lookAngle == null || sinceLastLook > 0.25) body.lookAngle = target;
  const dt = Math.min(0.05, Math.max(0, sinceLastLook));
  body.lookAngle = easeLookAngle(body.lookAngle, target, DRAWN_LOOK_SPEED * dt);
  body.lookTime = time;
  return lookFrame(Math.sin(body.lookAngle), -Math.cos(body.lookAngle), pet.data.slug);
}

function catFrame(cat) {
  if (cat.walk?.path) return lookFrame(cat.vx, cat.vy, cat.data.slug);
  const shot = oneShotFrame(cat);
  if (shot) return shot;
  const state = stateOf(cat);
  if (state !== 'idle') {
    const anim = ROWS[state];
    return { row: anim.row, col: Math.floor((time * 1000) / anim.ms + cat.data.number) % anim.frames };
  }
  const d = Math.hypot(cat.x - explorer.x, cat.y - explorer.y);
  if (d < NOTICE_RADIUS) return attentiveLook(cat, explorer.x - cat.x, explorer.y - 12 - (cat.y - 24));
  if (pointer.inside && Math.hypot(pointer.wx - cat.x, pointer.wy - cat.y) < 140) {
    return attentiveLook(cat, pointer.wx - cat.x, pointer.wy - (cat.y - 24));
  }
  return NEUTRAL;
}

function explorerFrame() {
  if (explorer.moving) return lookFrame(explorer.vx, explorer.vy, explorer.cat.data.slug);
  const shot = oneShotFrame(explorer.cat);
  if (shot) return shot;
  const near = nearestCat(NOTICE_RADIUS);
  if (near) return attentiveLook(explorer, near.x - explorer.x, near.y - explorer.y);
  if (explorer.face) return attentiveLook(explorer, explorer.face[0], explorer.face[1]);
  return NEUTRAL;
}

function catAt(wx, wy) {
  let hit = null;
  for (const cat of npcs()) {
    const w = CELL_W * PET_SCALE * 0.42;
    const top = ANCHOR_Y * PET_SCALE * 0.9;
    if (wx > cat.x - w && wx < cat.x + w && wy > cat.y - top && wy < cat.y + 4) {
      if (!hit || cat.y > hit.y) hit = cat;
    }
  }
  return hit;
}

// ---------------------------------------------------------------------------
// Rendering

function resize() {
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(canvas.clientWidth * dpr);
  canvas.height = Math.round(canvas.clientHeight * dpr);
}

function drawShadow(x, y, w) {
  ctx.fillStyle = 'rgba(0, 0, 0, 0.38)';
  ctx.beginPath();
  ctx.ellipse(x, y, w, w * 0.36, 0, 0, Math.PI * 2);
  ctx.fill();
}

// A radial glow squashed into a ground ellipse. Each colour is painted once
// into a small sprite; per frame it is only a scaled drawImage with alpha.
const glowSprites = new Map();
function glowSprite(r, g, b) {
  const key = `${r | 0},${g | 0},${b | 0}`;
  let sprite = glowSprites.get(key);
  if (!sprite) {
    sprite = document.createElement('canvas');
    sprite.width = 64;
    sprite.height = 32;
    const c = sprite.getContext('2d');
    const gradient = c.createRadialGradient(32, 16, 0, 32, 16, 32);
    gradient.addColorStop(0, `rgba(${key}, 1)`);
    gradient.addColorStop(1, `rgba(${key}, 0)`);
    c.fillStyle = gradient;
    c.beginPath();
    c.ellipse(32, 16, 32, 16, 0, 0, Math.PI * 2);
    c.fill();
    glowSprites.set(key, sprite);
  }
  return sprite;
}
function glow(x, y, [r, g, b], alpha, radius) {
  ctx.globalAlpha = Math.min(1, alpha);
  ctx.drawImage(glowSprite(r, g, b), x - radius, y - radius * 0.5, radius * 2, radius);
  ctx.globalAlpha = 1;
}

function drawAura(cat) {
  const near = Math.hypot(cat.x - explorer.x, cat.y - explorer.y) < NOTICE_RADIUS;
  const unmet = !met.has(cat.data.slug);
  const pulse = 0.5 + 0.5 * Math.sin(time * 2.4 + cat.data.number);
  const alpha = (near ? 0.55 : unmet ? 0.28 + pulse * 0.2 : 0.16) * (hoverCat === cat ? 1.4 : 1);
  glow(cat.x, cat.y - 2, cat.aura, alpha, 26 + pulse * 4);
}

// Preserve sprite proportions: only a small vertical footfall, no squash/stretch.
function drawPet(cat, x, y, frame, body = cat) {
  const lift = stepLift(body);
  drawShadow(x, y, 13 * (1 - lift * 0.04));
  ctx.save();
  ctx.translate(x, y - lift);
  ctx.drawImage(
    cat.image,
    frame.col * CELL_W * ATLAS_SCALE, frame.row * CELL_H * ATLAS_SCALE, CELL_W * ATLAS_SCALE, CELL_H * ATLAS_SCALE,
    -ANCHOR_X * PET_SCALE, -ANCHOR_Y * PET_SCALE,
    CELL_W * PET_SCALE, CELL_H * PET_SCALE,
  );
  ctx.restore();
}

function drawExplorer(withShadow = true) {
  const frame = explorerFrame();
  if (!withShadow) {
    const lift = stepLift(explorer);
    ctx.drawImage(
      explorer.cat.image,
      frame.col * CELL_W * ATLAS_SCALE, frame.row * CELL_H * ATLAS_SCALE, CELL_W * ATLAS_SCALE, CELL_H * ATLAS_SCALE,
      explorer.x - ANCHOR_X * PET_SCALE, explorer.y - lift - ANCHOR_Y * PET_SCALE,
      CELL_W * PET_SCALE, CELL_H * PET_SCALE,
    );
    return;
  }
  drawPet(explorer.cat, explorer.x, explorer.y, frame, explorer);
}

// Only solid props whose outline is fully contained by the authored polygon
// can be redrawn from the flat painting. Trees, lamps and banners contain
// pavement inside their rectangular crops; those patches visibly slice pets.
const drawableOccluders = world.occluders.filter((occ) => occ.id === 'statue' || occ.id === 'bus-stop');

function drawOccluder(occ) {
  const [x0, y0, x1, y1] = occ.box || (occ.box = bbox(occ.points));
  ctx.save();
  ctx.beginPath();
  occ.points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.closePath();
  ctx.clip();
  ctx.drawImage(base, x0, y0, x1 - x0, y1 - y0, x0, y0, x1 - x0, y1 - y0);
  ctx.restore();
}

function render() {
  const dpr = canvas.width / canvas.clientWidth;
  const [w, h] = viewSize();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#05070d';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const scale = camera.zoom * dpr;
  const tx = Math.round((w / 2 - camera.x * camera.zoom) * dpr);
  const ty = Math.round((h / 2 - camera.y * camera.zoom) * dpr);
  ctx.setTransform(scale, 0, 0, scale, tx, ty);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(base, 0, 0);
  // Visible map rectangle (plus a margin for sprites and glows): anything
  // outside it is skipped, which matters on phones where the view is small.
  const margin = 90;
  const view = {
    x0: camera.x - w / 2 / camera.zoom - margin, x1: camera.x + w / 2 / camera.zoom + margin,
    y0: camera.y - h / 2 / camera.zoom - margin, y1: camera.y + h / 2 / camera.zoom + margin,
  };
  const onScreen = (x, y) => x > view.x0 && x < view.x1 && y > view.y0 && y < view.y1;
  const visibleNpcs = npcs().filter((cat) => onScreen(cat.x, cat.y));
  drawLandmarks(ctx, time, landmarkImages, onScreen);

  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (const cat of visibleNpcs) drawAura(cat);
  glow(explorer.x, explorer.y - 2, explorer.cat.aura, 0.4, 30);
  ctx.restore();

  // "You" ring under the explorer.
  ctx.strokeStyle = `rgba(143, 252, 255, ${0.45 + 0.25 * Math.sin(time * 3)})`;
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.ellipse(explorer.x, explorer.y, 15, 5.5, 0, 0, Math.PI * 2);
  ctx.stroke();

  fx.drawGround(ctx);

  // Cats perched on props (`front`) draw above every occluder.
  const drawables = [
    ...visibleNpcs.map((cat) => ({
      y: cat.home?.front ? 1e6 + cat.y : cat.y,
      draw: () => drawPet(cat, cat.x, cat.y, catFrame(cat)),
    })),
    { y: explorer.y, draw: drawExplorer },
    ...drawableOccluders.map((occ) => ({ y: occ.baseY, draw: () => drawOccluder(occ) })),
  ];
  drawables.sort((a, b) => a.y - b.y);
  for (const d of drawables) d.draw();
  // Only reveal the explorer through an actual foreground occluder. Drawing
  // this pass unconditionally created a grey duplicate beside nearby cats.
  const explorerOccluded = drawableOccluders.some((occ) =>
    occ.baseY >= explorer.y && pointInPoly(explorer.x, explorer.y - 22, occ.points));
  if (explorerOccluded) {
    ctx.globalAlpha = 0.3;
    drawExplorer(false);
    ctx.globalAlpha = 1;
  }

  fx.drawAir(ctx, time);
  editor?.draw(ctx, camera.zoom);
}

// ---------------------------------------------------------------------------
// Input

canvas.addEventListener('pointermove', (event) => {
  pointer.sx = event.offsetX;
  pointer.sy = event.offsetY;
  [pointer.wx, pointer.wy] = screenToWorld(pointer.sx, pointer.sy);
  pointer.inside = true;
  if (editor?.active && editor.pointerMove(pointer)) return;
  if (pointer.down && camera.mode === 'overview') {
    const dx = event.offsetX - pointer.down.sx;
    const dy = event.offsetY - pointer.down.sy;
    if (Math.hypot(dx, dy) > 6) pointer.down.dragged = true;
    camera.x = pointer.down.cx - dx / camera.zoom;
    camera.y = pointer.down.cy - dy / camera.zoom;
  }
});

canvas.addEventListener('pointerleave', () => { pointer.inside = false; });

canvas.addEventListener('pointerdown', (event) => {
  try { canvas.setPointerCapture(event.pointerId); } catch { /* pointer already gone */ }
  pointer.sx = event.offsetX;
  pointer.sy = event.offsetY;
  [pointer.wx, pointer.wy] = screenToWorld(pointer.sx, pointer.sy);
  pointer.down = { sx: event.offsetX, sy: event.offsetY, cx: camera.x, cy: camera.y, dragged: false };
  if (editor?.active) editor.pointerDown(pointer, event);
});

canvas.addEventListener('pointerup', (event) => {
  const down = pointer.down;
  pointer.down = null;
  if (editor?.active) { editor.pointerUp(pointer, event); return; }
  if (!down || down.dragged) return;
  const [wx, wy] = screenToWorld(event.offsetX, event.offsetY);
  if (camera.mode === 'overview') setMode('follow');
  const cat = catAt(wx, wy);
  if (cat) talkTo(cat); else goTo(wx, wy);
});

canvas.addEventListener('wheel', (event) => {
  event.preventDefault();
  if (camera.mode !== 'follow') return;
  camera.userZoom = Math.min(1.6, Math.max(minUserZoom(), camera.userZoom * (event.deltaY > 0 ? 0.9 : 1.1)));
}, { passive: false });

window.addEventListener('keydown', (event) => {
  if (event.target.closest?.('input, textarea')) return;
  const key = event.key.toLowerCase();
  if (key === 'f2' || (key === '`' && editor)) { event.preventDefault(); toggleEditor(); return; }
  if (editor?.active && editor.keyDown(event)) return;
  if (['arrowleft', 'arrowright', 'arrowup', 'arrowdown', ' '].includes(key)) event.preventDefault();
  if (key === 'escape') { ui.closeAll(); return; }
  if (key === 'm') { setMode(camera.mode === 'overview' ? 'follow' : 'overview'); return; }
  if (key === 'e' || key === 'enter' || key === ' ') {
    const cat = nearestCat(TALK_RADIUS * 1.5);
    if (cat) arriveAt(cat);
    return;
  }
  keys.add(key);
  if (camera.mode === 'overview' && ['w', 'a', 's', 'd', 'arrowleft', 'arrowright', 'arrowup', 'arrowdown'].includes(key)) setMode('follow');
});
window.addEventListener('keyup', (event) => keys.delete(event.key.toLowerCase()));
window.addEventListener('blur', () => keys.clear());
window.addEventListener('resize', resize);

function setMode(mode) {
  camera.mode = mode;
  ui.setMode(mode);
}

// ---------------------------------------------------------------------------
// UI + editor wiring

setupMusic(document.querySelector('#music'));

const ui = createUI({
  world,
  cats,
  isMet: (cat) => met.has(cat.data.slug),
  isExplorer: (cat) => cat === explorer.cat,
  getCompletionTime: () => completionTime,
  onTravel: (cat) => {
    setMode('follow');
    if (Math.hypot(cat.x - explorer.x, cat.y - explorer.y) <= TALK_RADIUS) arriveAt(cat);
    else fastTravel(approachPoint(cat), cat);
  },
  onDistrict: (district) => {
    setMode('follow');
    fastTravel(district.spawn);
  },
  onMode: (mode) => setMode(mode),
  onPlayAs: playAs,
  onCatState: (cat, state) => { cat.state = state === 'idle' ? null : state; },
  onGlobalState: (state) => {
    globalState = state;
    for (const cat of cats) cat.state = null;
    fx.fountainBoost = state === 'ready' ? 1.5 : state === 'working' ? 0.6 : 0;
  },
});
const alreadyComplete = met.size === cats.length && store.get(ACHIEVEMENT_SHOWN_KEY, false);
updateProgress();
ui.setExplorer(explorer.cat);
// Came back with every cat found: YOU WIN again (see ui.celebrate for how often).
if (alreadyComplete) setTimeout(() => ui.celebrate(false), 900);

let editor = null;
// The world editor is a local authoring tool (it saves through server.mjs);
// on the public site F2 / ?edit do nothing.
const EDITOR_ALLOWED = ['localhost', '127.0.0.1'].includes(location.hostname);
async function toggleEditor() {
  if (!EDITOR_ALLOWED) return;
  if (!editor) {
    const { createEditor } = await import('./editor.js');
    editor = createEditor({
      world, nav, canvas, camera, explorer,
      cats: npcs,
      onChange: () => { for (const o of world.occluders) { delete o.box; delete o.cutout; } },
    });
  }
  editor.toggle();
}
if (params.has('edit')) toggleEditor();

// ---------------------------------------------------------------------------
// Loop

function updateHover() {
  hoverCat = pointer.inside && !editor?.active ? catAt(pointer.wx, pointer.wy) : null;
  canvas.classList.toggle('is-over-cat', !!hoverCat);
  const talkable = nearestCat(TALK_RADIUS * 1.5);
  const tagged = hoverCat || talkable;
  if (tagged) {
    const [sx, sy] = worldToScreen(tagged.x, tagged.y - ANCHOR_Y * PET_SCALE - 2);
    ui.showTag(tagged, sx, sy, tagged === talkable);
  } else {
    ui.hideTag();
  }
}

function tick(dt) {
  time += dt;
  if (!editor?.active) updateExplorer(dt);
  updateCats(dt);
  updateCamera(dt);
  fx.update(dt);
  [pointer.wx, pointer.wy] = screenToWorld(pointer.sx, pointer.sy);
  updateHover();
}

let last = performance.now();
function frame(now) {
  // Clamp both ways: a frame timestamp can precede the previous one (tab
  // resumes, long tasks), and a negative step would run effects backwards.
  tick(Math.max(0, Math.min(0.05, (now - last) / 1000)));
  last = now;
  render();
  requestAnimationFrame(frame);
}

resize();
camera.zoom = followZoom();
clampCamera();
document.body.classList.add('is-ready');
requestAnimationFrame(frame);

// Debug handle. step(seconds) advances the simulation by hand (for throttled
// or headless tabs).
window.district = {
  world, nav, cats, explorer, camera, goTo, talkTo, setMode, playAs,
  step(seconds = 1) {
    for (let t = 0; t < seconds; t += 1 / 60) tick(1 / 60);
    last = performance.now();
    render();
  },
};
