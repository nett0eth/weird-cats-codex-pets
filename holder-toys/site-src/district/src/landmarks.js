// Transparent voxel emblems. The silhouettes are sampled once from the
// supplied/official SVGs, then extruded and projected onto the 2.5D map.
// No sign plates, ground shadows or extra DOM layers are involved.

const cache = new Map();

const marks = [
  { key: 'openai', x: 876, y: 412, n: 27, crop: [769, 228, 269, 266],
    neon: '#2979ff', white: true, speed: 0.43, phase: 0, size: 72, scale: 1.4 },
  { key: 'robinhood', x: 796, y: 184, n: 22, crop: [0, 0, 165, 200],
    neon: '#bdff18', speed: 0.29, phase: 1.8, size: 60, scale: 1.35 },
  { key: 'opensea', x: 1095, y: 665, n: 26, whiteOnly: true,
    neon: '#39caff', speed: 0.36, phase: 2.5, size: 72, scale: 1.5 },
];

function shaded(rgb, factor) {
  return `rgb(${rgb.map((channel) => Math.round(channel * factor)).join(',')})`;
}

function buildMark(image, mark) {
  const sample = document.createElement('canvas');
  sample.width = sample.height = mark.n;
  const sampleCtx = sample.getContext('2d', { willReadFrequently: true });
  const crop = mark.crop || [0, 0, image.naturalWidth, image.naturalHeight];
  sampleCtx.drawImage(image, ...crop, 0, 0, mark.n, mark.n);
  const rgba = sampleCtx.getImageData(0, 0, mark.n, mark.n).data;
  const grid = Array.from({ length: mark.n }, () => Array(mark.n).fill(null));
  for (let y = 0; y < mark.n; y++) {
    for (let x = 0; x < mark.n; x++) {
      const i = (y * mark.n + x) * 4;
      const [r, g, b, a] = rgba.slice(i, i + 4);
      if (a < 145 || (mark.whiteOnly && Math.min(r, g, b) < 175)) continue;
      grid[y][x] = mark.white ? [247, 251, 255] : [r, g, b];
    }
  }

  const faces = [];
  const add = (corners, normal, color) => faces.push({ corners, normal, color });
  const filled = (x, y) => grid[y]?.[x] != null;
  const half = mark.n / 2;
  for (let y = 0; y < mark.n; y++) {
    for (let x = 0; x < mark.n; x++) {
      const rgb = grid[y][x];
      if (!rgb) continue;
      const l = x - half, r = l + 1, t = y - half, b = t + 1;
      const near = 2.4, far = -2.4;
      add([[l,t,near],[r,t,near],[r,b,near],[l,b,near]], [0,0,1], shaded(rgb, 1));
      add([[r,t,far],[l,t,far],[l,b,far],[r,b,far]], [0,0,-1], shaded(rgb, 0.67));
      if (!filled(x - 1, y)) add([[l,t,far],[l,t,near],[l,b,near],[l,b,far]], [-1,0,0], shaded(rgb, 0.57));
      if (!filled(x + 1, y)) add([[r,t,near],[r,t,far],[r,b,far],[r,b,near]], [1,0,0], shaded(rgb, 0.72));
      if (!filled(x, y - 1)) add([[l,t,far],[r,t,far],[r,t,near],[l,t,near]], [0,-1,0], shaded(rgb, 0.93));
      if (!filled(x, y + 1)) add([[l,b,near],[r,b,near],[r,b,far],[l,b,far]], [0,1,0], shaded(rgb, 0.48));
    }
  }

  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = mark.size;
  return { faces, canvas, ctx: canvas.getContext('2d') };
}

function rotate([x, y, z], cos, sin, pitchCos, pitchSin) {
  const rx = x * cos + z * sin;
  const rz = -x * sin + z * cos;
  return [rx, y * pitchCos - rz * pitchSin, y * pitchSin + rz * pitchCos];
}

function renderMark(sprite, mark, seconds) {
  const { ctx, canvas, faces } = sprite;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  // A slow three-quarter turn preserves the logo's readable face at every
  // point in the cycle, while the visible side faces provide real depth.
  const angle = Math.sin(seconds * mark.speed + mark.phase) * 0.95;
  const cos = Math.cos(angle), sin = Math.sin(angle);
  const pitch = -0.13 + 0.06 * Math.sin(seconds * 0.8 + mark.phase);
  const pitchCos = Math.cos(pitch), pitchSin = Math.sin(pitch);
  const visible = [];
  for (const face of faces) {
    const normal = rotate(face.normal, cos, sin, pitchCos, pitchSin);
    if (normal[2] <= 0.015) continue;
    const points = face.corners.map((corner) => {
      const [x, y, z] = rotate(corner, cos, sin, pitchCos, pitchSin);
      const perspective = 1 + z / 80;
      return [canvas.width / 2 + x * mark.scale * perspective,
        canvas.height / 2 + y * mark.scale * perspective, z];
    });
    visible.push({ points, depth: points.reduce((sum, p) => sum + p[2], 0), color: face.color });
  }
  visible.sort((a, b) => a.depth - b.depth);
  for (const face of visible) {
    ctx.fillStyle = face.color;
    ctx.beginPath();
    ctx.moveTo(face.points[0][0], face.points[0][1]);
    for (let i = 1; i < 4; i++) ctx.lineTo(face.points[i][0], face.points[i][1]);
    ctx.closePath();
    ctx.fill();
  }
}

const GLOW_PAD = 28;
const REDRAW_EVERY = 1 / 15; // seconds; the turn is slow, 15 fps reads as smooth

function refreshGlow(sprite, mark) {
  if (!sprite.glow) {
    sprite.glow = document.createElement('canvas');
    sprite.glow.width = sprite.glow.height = mark.size + GLOW_PAD * 2;
    sprite.glowCtx = sprite.glow.getContext('2d');
  }
  const g = sprite.glowCtx;
  g.clearRect(0, 0, sprite.glow.width, sprite.glow.height);
  g.shadowColor = mark.neon;
  g.shadowBlur = mark.key === 'openai' ? 21 : 13;
  g.drawImage(sprite.canvas, GLOW_PAD, GLOW_PAD);
  g.shadowBlur = 0;
  g.drawImage(sprite.canvas, GLOW_PAD, GLOW_PAD);
}

export function drawLandmarks(ctx, seconds, images, onScreen = () => true) {
  for (const mark of marks) {
    if (!onScreen(mark.x, mark.y)) continue;
    const image = images[mark.key];
    if (!image?.complete || !image.naturalWidth) continue;
    if (!cache.has(mark.key)) cache.set(mark.key, buildMark(image, mark));
    const sprite = cache.get(mark.key);
    if (!sprite.glow || Math.abs(seconds - sprite.renderedAt) >= REDRAW_EVERY) {
      renderMark(sprite, mark, seconds);
      refreshGlow(sprite, mark);
      sprite.renderedAt = seconds;
    }
    const bob = Math.sin(seconds * 1.45 + mark.phase) * (mark.key === 'openai' ? 2.5 : 1.6);
    const half = mark.size / 2 + GLOW_PAD;
    ctx.drawImage(sprite.glow, mark.x - half, mark.y + bob - half);
  }
}
