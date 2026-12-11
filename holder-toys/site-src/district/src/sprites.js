// Codex Pet atlases: 8 × 11 grid of 192 × 208 cells, same layout as the gallery.

export const CELL_W = 192;
export const CELL_H = 208;
// Where the feet sit inside an atlas cell.
export const ANCHOR_X = 96;
export const ANCHOR_Y = 184;

// Phones and tablets load half-resolution atlases (…-half.webp): a quarter of
// the download and of the decoded memory (25 full atlases decode to ~350 MB).
// CELL_* stay in full-atlas units; multiply source rects by ATLAS_SCALE.
export const ATLAS_SCALE = typeof matchMedia === 'function' && matchMedia('(max-width: 1024px), (pointer: coarse)').matches ? 0.5 : 1;
export const atlasUrl = (asset) => (ATLAS_SCALE === 1 ? asset : asset.replace(/\.webp$/, '-half.webp'));

// Atlas rows used on the map.
export const ROWS = {
  idle: { row: 0, frames: 6, ms: 170 },
  wave: { row: 3, frames: 4, ms: 200, once: true },
  hop: { row: 4, frames: 5, ms: 110, once: true },
  waiting: { row: 6, frames: 6, ms: 240 },
  working: { row: 7, frames: 6, ms: 150 },
  ready: { row: 8, frames: 6, ms: 220 },
};
export const NEUTRAL = { row: 0, col: 6 };

// Look directions: 0 = up, 4 = right, 8 = down, 12 = left (16 steps).
// In several atlases the upward frames are drawn as the back of the head on a
// forward-facing body, which reads as the head spinning round. Per cat:
//  - every direction shows the face: all 16 allowed;
//  - only straight up is the back of the head: that one becomes the front pose;
//  - the whole upper arc (13–3) is the back of the head: up-diagonals become
//    the sides and straight up becomes the front pose.
const FULL_LOOK = new Set(['violet', 'smoke', 'lucky', 'glitch', 'beanie']);
const BACK_ONLY_STRAIGHT_UP = new Set(['stereo', 'hypno', 'rusty', 'spectrum']);
// Returns a safe direction, or null for "use the front pose".
export function safeLookDir(dir, slug) {
  if (!slug || FULL_LOOK.has(slug)) return dir;
  if (dir === 0) return null;
  if (BACK_ONLY_STRAIGHT_UP.has(slug)) return dir;
  if (dir >= 13) return 12;
  if (dir <= 3) return 4;
  return dir;
}

// 16-way look frames, same mapping as the gallery page mascot.
export function lookFrame(dx, dy, slug) {
  const raw = Math.round(((Math.atan2(dx, -dy) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 8)) % 16;
  const dir = safeLookDir(raw, slug);
  if (dir === null) return NEUTRAL;
  return { row: 9 + Math.floor(dir / 8), col: dir % 8 };
}

export function easeLookAngle(current, target, maxStep) {
  const turn = Math.atan2(Math.sin(target - current), Math.cos(target - current));
  return current + Math.max(-maxStep, Math.min(maxStep, turn));
}

// New individually drawn directions need the same gentle cadence as the
// approved Violet pilot. Add a cat here only after its atlas passes review.
export const DRAWN_HEAD_TURN_NUMBERS = new Set([
  1, 2, 3, 5, 6, 8, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25,
]);

// Dominant saturated colour of the neutral frame, used for the cat's aura.
export function auraColor(image) {
  const canvas = document.createElement('canvas');
  canvas.width = 48;
  canvas.height = 52;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const s = ATLAS_SCALE;
  ctx.drawImage(image, NEUTRAL.col * CELL_W * s, NEUTRAL.row * CELL_H * s, CELL_W * s, CELL_H * s, 0, 0, 48, 52);
  const { data } = ctx.getImageData(0, 0, 48, 52);
  const buckets = new Array(12).fill(0).map(() => ({ n: 0, r: 0, g: 0, b: 0 }));
  for (let i = 0; i < data.length; i += 4) {
    const [r, g, b, a] = [data[i], data[i + 1], data[i + 2], data[i + 3]];
    if (a < 200) continue;
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    if (max < 70 || max - min < 60) continue;
    let h;
    if (max === r) h = ((g - b) / (max - min) + 6) % 6;
    else if (max === g) h = (b - r) / (max - min) + 2;
    else h = (r - g) / (max - min) + 4;
    const bucket = buckets[Math.floor(h * 2) % 12];
    bucket.n++; bucket.r += r; bucket.g += g; bucket.b += b;
  }
  const best = buckets.reduce((a, b) => (b.n > a.n ? b : a));
  if (best.n < 8) return [180, 120, 255];
  return [best.r / best.n, best.g / best.n, best.b / best.n].map((v) => Math.min(255, v * 1.15));
}

// Small neutral-frame thumbnail (data URL) for lists: painting 25 full atlases
// scaled down on every scroll frame made the collection stutter.
export function neutralThumb(image) {
  const canvas = document.createElement('canvas');
  canvas.width = 48;
  canvas.height = 52;
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  const s = ATLAS_SCALE;
  ctx.drawImage(image, NEUTRAL.col * CELL_W * s, NEUTRAL.row * CELL_H * s, CELL_W * s, CELL_H * s, 0, 0, 48, 52);
  return canvas.toDataURL('image/png');
}
