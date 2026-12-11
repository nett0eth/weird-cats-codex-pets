// Walkability grid + A* pathfinding over the flat concept art.
// The walkable area is the union of `walk` polygons minus `block` polygons.

export function pointInPoly(x, y, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

export class NavGrid {
  constructor(world, cell = 6) {
    this.cell = cell;
    this.cols = Math.ceil(world.size[0] / cell);
    this.rows = Math.ceil(world.size[1] / cell);
    this.rebuild(world);
  }

  rebuild(world) {
    const { cols, rows, cell } = this;
    this.walk = new Uint8Array(cols * rows);
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = c * cell + cell / 2;
        const y = r * cell + cell / 2;
        const inWalk = world.walk.some((p) => pointInPoly(x, y, p.points));
        const inBlock = inWalk && world.block.some((p) => pointInPoly(x, y, p.points));
        this.walk[r * cols + c] = inWalk && !inBlock ? 1 : 0;
      }
    }
  }

  cellOf(x, y) {
    return [Math.floor(x / this.cell), Math.floor(y / this.cell)];
  }

  isWalkableCell(c, r) {
    return c >= 0 && r >= 0 && c < this.cols && r < this.rows && this.walk[r * this.cols + c] === 1;
  }

  isWalkable(x, y) {
    const [c, r] = this.cellOf(x, y);
    return this.isWalkableCell(c, r);
  }

  center(c, r) {
    return [c * this.cell + this.cell / 2, r * this.cell + this.cell / 2];
  }

  // Nearest walkable cell center to (x, y), searching outward in rings.
  nearestWalkable(x, y, maxRadius = 80) {
    const [c0, r0] = this.cellOf(x, y);
    if (this.isWalkableCell(c0, r0)) return [x, y];
    let best = null;
    let bestD = Infinity;
    for (let ring = 1; ring <= maxRadius; ring++) {
      for (let dc = -ring; dc <= ring; dc++) {
        for (let dr = -ring; dr <= ring; dr++) {
          if (Math.max(Math.abs(dc), Math.abs(dr)) !== ring) continue;
          if (!this.isWalkableCell(c0 + dc, r0 + dr)) continue;
          const [cx, cy] = this.center(c0 + dc, r0 + dr);
          const d = (cx - x) ** 2 + (cy - y) ** 2;
          if (d < bestD) { bestD = d; best = [cx, cy]; }
        }
      }
      if (best) return best;
    }
    return null;
  }

  // Grid line of sight (supercover walk along the segment).
  lineOfSight(x0, y0, x1, y1) {
    const steps = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / (this.cell / 2));
    for (let i = 1; i <= steps; i++) {
      const t = i / steps;
      if (!this.isWalkable(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)) return false;
    }
    return true;
  }

  findPath(sx, sy, tx, ty) {
    const start = this.nearestWalkable(sx, sy, 6);
    const goal = this.nearestWalkable(tx, ty);
    if (!start || !goal) return null;
    const { cols, rows } = this;
    const [sc, sr] = this.cellOf(...start);
    const [gc, gr] = this.cellOf(...goal);
    const startId = sr * cols + sc;
    const goalId = gr * cols + gc;
    const g = new Float32Array(cols * rows).fill(Infinity);
    const from = new Int32Array(cols * rows).fill(-1);
    const closed = new Uint8Array(cols * rows);
    const heap = new MinHeap();
    const h = (c, r) => {
      const dx = Math.abs(c - gc);
      const dy = Math.abs(r - gr);
      return dx + dy + (Math.SQRT2 - 2) * Math.min(dx, dy);
    };
    g[startId] = 0;
    heap.push(startId, h(sc, sr));
    const dirs = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, 1, Math.SQRT2], [-1, -1, Math.SQRT2]];
    let found = false;
    let guard = 0;
    while (heap.size && guard++ < 200000) {
      const id = heap.pop();
      if (id === goalId) { found = true; break; }
      if (closed[id]) continue;
      closed[id] = 1;
      const c = id % cols;
      const r = (id / cols) | 0;
      for (const [dc, dr, cost] of dirs) {
        const nc = c + dc;
        const nr = r + dr;
        if (!this.isWalkableCell(nc, nr)) continue;
        // No corner cutting through walls.
        if (dc && dr && (!this.isWalkableCell(c + dc, r) || !this.isWalkableCell(c, r + dr))) continue;
        const nid = nr * cols + nc;
        const ng = g[id] + cost;
        if (ng < g[nid]) {
          g[nid] = ng;
          from[nid] = id;
          heap.push(nid, ng + h(nc, nr));
        }
      }
    }
    if (!found) return null;
    const cells = [];
    for (let id = goalId; id !== -1; id = from[id]) cells.push(this.center(id % cols, (id / cols) | 0));
    cells.reverse();
    cells[cells.length - 1] = goal;
    return this.smooth([start, ...cells]);
  }

  // String-pull: keep only the waypoints needed to keep line of sight.
  smooth(points) {
    if (points.length < 3) return points.slice(1);
    const out = [];
    let anchor = points[0];
    for (let i = 2; i < points.length; i++) {
      if (!this.lineOfSight(anchor[0], anchor[1], points[i][0], points[i][1])) {
        out.push(points[i - 1]);
        anchor = points[i - 1];
      }
    }
    out.push(points[points.length - 1]);
    return out;
  }
}

class MinHeap {
  constructor() { this.ids = []; this.keys = []; }
  get size() { return this.ids.length; }
  push(id, key) {
    const { ids, keys } = this;
    let i = ids.length;
    ids.push(id); keys.push(key);
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (keys[p] <= key) break;
      ids[i] = ids[p]; keys[i] = keys[p];
      i = p;
    }
    ids[i] = id; keys[i] = key;
  }
  pop() {
    const { ids, keys } = this;
    const top = ids[0];
    const lastId = ids.pop();
    const lastKey = keys.pop();
    if (ids.length) {
      let i = 0;
      for (;;) {
        const l = 2 * i + 1;
        if (l >= ids.length) break;
        const r = l + 1;
        const m = r < ids.length && keys[r] < keys[l] ? r : l;
        if (keys[m] >= lastKey) break;
        ids[i] = ids[m]; keys[i] = keys[m];
        i = m;
      }
      ids[i] = lastId; keys[i] = lastKey;
    }
    return top;
  }
}
