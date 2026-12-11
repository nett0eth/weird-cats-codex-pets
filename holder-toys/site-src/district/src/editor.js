// In-game world editor (F2 or ?edit). Edits world.json in place:
//   drag vertices / cats / spawn · drag empty space to pan · wheel to zoom
//   N new walk polygon · B new block · O new occluder · Enter finish · Esc cancel
//   Shift+click on an edge inserts a vertex · Delete removes the hovered vertex
//   Ctrl+Delete removes the hovered polygon · G toggles the walk grid · Ctrl+S saves

const LAYERS = {
  walk: { color: '#4dff7a', fill: 'rgba(77, 255, 122, 0.10)' },
  block: { color: '#ff4d6a', fill: 'rgba(255, 77, 106, 0.16)' },
  occluders: { color: '#26e7f1', fill: 'rgba(38, 231, 241, 0.12)' },
  districts: { color: '#ffd35a', fill: 'rgba(0, 0, 0, 0)' },
  zones: { color: '#b07bff', fill: 'rgba(0, 0, 0, 0)' },
};

export function createEditor({ world, nav, cats, canvas, camera, explorer, onChange }) {
  let active = false;
  let showGrid = true;
  let drag = null;           // { kind, target, index } | { kind: 'pan', ... }
  let hover = null;
  let drawing = null;        // { layer, points }
  let gridCanvas = null;
  let dirty = false;
  let previousMode = 'follow';

  const panel = document.createElement('div');
  panel.className = 'editor pixel-panel';
  panel.innerHTML = `
    <strong>EDITOR</strong><span class="coords">—</span>
    <span class="mode">drag vertices · N walk · B block · O occluder</span>
    <button type="button" data-act="grid">Grid</button>
    <button type="button" data-act="save">Save</button>
    <button type="button" data-act="download">Download JSON</button>
    <button type="button" data-act="exit">Exit (F2)</button>`;
  Object.assign(panel.style, { left: '50%', top: '16px', transform: 'translateX(-50%)', display: 'none', gap: '8px', alignItems: 'center', padding: '6px 8px', fontSize: '12px', zIndex: 6 });
  document.body.append(panel);
  const coords = panel.querySelector('.coords');
  const modeLabel = panel.querySelector('.mode');
  panel.addEventListener('click', (event) => {
    const act = event.target.dataset?.act;
    if (act === 'grid') showGrid = !showGrid;
    if (act === 'save') save();
    if (act === 'download') download();
    if (act === 'exit') toggle();
  });

  const polysOf = (layer) => world[layer] || [];
  const round = (v) => Math.round(v);

  function rebuildGrid() {
    nav.rebuild(world);
    gridCanvas = document.createElement('canvas');
    gridCanvas.width = nav.cols;
    gridCanvas.height = nav.rows;
    const g = gridCanvas.getContext('2d');
    const image = g.createImageData(nav.cols, nav.rows);
    for (let i = 0; i < nav.walk.length; i++) {
      if (!nav.walk[i]) continue;
      image.data.set([77, 255, 122, 70], i * 4);
    }
    g.putImageData(image, 0, 0);
  }

  function changed(rebuild = false) {
    dirty = true;
    if (rebuild) rebuildGrid();
    onChange?.();
    modeLabel.textContent = drawing ? `drawing ${drawing.layer}: click points, Enter finishes` : 'unsaved changes';
  }

  function pickVertex(wx, wy) {
    const r = 7 / camera.zoom;
    for (const layer of Object.keys(LAYERS)) {
      for (const poly of polysOf(layer)) {
        const index = poly.points.findIndex(([x, y]) => Math.hypot(x - wx, y - wy) < r);
        if (index >= 0) return { kind: 'vertex', layer, target: poly, index };
      }
    }
    for (const cat of cats()) {
      if (cat.home && Math.hypot(cat.home.x - wx, cat.home.y - wy) < 9 / camera.zoom + 4) return { kind: 'cat', target: cat };
    }
    if (Math.hypot(world.spawn[0] - wx, world.spawn[1] - wy) < 8 / camera.zoom + 3) return { kind: 'spawn' };
    for (const d of world.districts) {
      if (d.spawn && Math.hypot(d.spawn[0] - wx, d.spawn[1] - wy) < 8 / camera.zoom + 3) return { kind: 'dspawn', target: d };
    }
    if (world.fountain && Math.hypot(world.fountain.x - wx, world.fountain.y - wy) < 8 / camera.zoom + 3) return { kind: 'fountain' };
    return null;
  }

  function pickEdge(wx, wy) {
    let best = null;
    let bestD = 8 / camera.zoom;
    for (const layer of Object.keys(LAYERS)) {
      for (const poly of polysOf(layer)) {
        const pts = poly.points;
        for (let i = 0; i < pts.length; i++) {
          const [ax, ay] = pts[i];
          const [bx, by] = pts[(i + 1) % pts.length];
          const len2 = (bx - ax) ** 2 + (by - ay) ** 2 || 1;
          const t = Math.max(0, Math.min(1, ((wx - ax) * (bx - ax) + (wy - ay) * (by - ay)) / len2));
          const d = Math.hypot(ax + t * (bx - ax) - wx, ay + t * (by - ay) - wy);
          if (d < bestD) { bestD = d; best = { poly, index: i + 1, layer }; }
        }
      }
    }
    return best;
  }

  function toggle() {
    active = !active;
    panel.style.display = active ? 'flex' : 'none';
    document.body.classList.toggle('is-editing', active);
    if (active) {
      previousMode = camera.mode === 'edit' ? 'follow' : camera.mode;
      camera.mode = 'edit';
      camera.editZoom = camera.zoom;
      rebuildGrid();
    } else {
      camera.mode = previousMode;
      drawing = null;
    }
  }

  async function save() {
    const body = JSON.stringify(world, null, 2);
    try {
      const response = await fetch('world.json', { method: 'PUT', body });
      if (!response.ok) throw new Error(await response.text());
      dirty = false;
      modeLabel.textContent = `saved ${new Date().toLocaleTimeString()}`;
    } catch (error) {
      modeLabel.textContent = 'no edit server: use Download JSON';
      console.warn(error);
    }
  }

  function download() {
    const blob = new Blob([JSON.stringify(world, null, 2)], { type: 'application/json' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'world.json';
    link.click();
    URL.revokeObjectURL(link.href);
  }

  window.addEventListener('beforeunload', (event) => { if (dirty) event.preventDefault(); });
  canvas.addEventListener('wheel', (event) => {
    if (!active) return;
    camera.editZoom = Math.min(8, Math.max(0.4, camera.editZoom * (event.deltaY > 0 ? 0.88 : 1.14)));
  }, { passive: true });

  return {
    get active() { return active; },
    toggle,

    pointerDown(pointer, event) {
      const { wx, wy } = pointer;
      if (drawing) {
        drawing.points.push([round(wx), round(wy)]);
        return;
      }
      if (event.shiftKey) {
        const edge = pickEdge(wx, wy);
        if (edge) {
          edge.poly.points.splice(edge.index, 0, [round(wx), round(wy)]);
          drag = { kind: 'vertex', layer: edge.layer, target: edge.poly, index: edge.index };
          changed(false);
          return;
        }
      }
      drag = pickVertex(wx, wy) || { kind: 'pan', sx: pointer.sx, sy: pointer.sy, cx: camera.x, cy: camera.y };
    },

    pointerMove(pointer) {
      const { wx, wy } = pointer;
      coords.textContent = `${round(wx)}, ${round(wy)}`;
      hover = pickVertex(wx, wy);
      if (!drag) return true;
      if (drag.kind === 'pan') {
        camera.x = drag.cx - (pointer.sx - drag.sx) / camera.zoom;
        camera.y = drag.cy - (pointer.sy - drag.sy) / camera.zoom;
      } else if (drag.kind === 'vertex') {
        drag.target.points[drag.index] = [round(wx), round(wy)];
        if (drag.layer === 'occluders') drag.target.baseY = Math.max(...drag.target.points.map((p) => p[1]));
        changed(false);
      } else if (drag.kind === 'cat') {
        // Moves the spot (saved) and the live cat together.
        const cat = drag.target;
        cat.data.x = cat.home.x = cat.x = round(wx);
        cat.data.y = cat.home.y = cat.y = round(wy);
        changed(false);
      } else if (drag.kind === 'spawn') {
        world.spawn = [round(wx), round(wy)];
        explorer.x = world.spawn[0];
        explorer.y = world.spawn[1];
        changed(false);
      } else if (drag.kind === 'dspawn') {
        drag.target.spawn = [round(wx), round(wy)];
        changed(false);
      } else if (drag.kind === 'fountain') {
        world.fountain = { x: round(wx), y: round(wy) };
        changed(false);
      }
      return true;
    },

    pointerUp() {
      if (drag && drag.kind === 'vertex' && (drag.layer === 'walk' || drag.layer === 'block')) rebuildGrid();
      drag = null;
    },

    keyDown(event) {
      const key = event.key.toLowerCase();
      if ((event.ctrlKey || event.metaKey) && key === 's') { event.preventDefault(); save(); return true; }
      if (key === 'g') { showGrid = !showGrid; return true; }
      if (!drawing && ['n', 'b', 'o'].includes(key)) {
        drawing = { layer: key === 'n' ? 'walk' : key === 'b' ? 'block' : 'occluders', points: [] };
        modeLabel.textContent = `drawing ${drawing.layer}: click points, Enter finishes`;
        return true;
      }
      if (drawing && key === 'enter') {
        if (drawing.points.length >= 3) {
          const poly = { id: `${drawing.layer}-${Date.now().toString(36)}`, points: drawing.points };
          if (drawing.layer === 'occluders') poly.baseY = Math.max(...poly.points.map((p) => p[1]));
          world[drawing.layer].push(poly);
        }
        drawing = null;
        changed(true);
        return true;
      }
      if (key === 'escape' && drawing) { drawing = null; modeLabel.textContent = 'cancelled'; return true; }
      if ((key === 'delete' || key === 'backspace') && hover?.kind === 'vertex') {
        const list = world[hover.layer];
        if (event.ctrlKey || hover.target.points.length <= 3) list.splice(list.indexOf(hover.target), 1);
        else hover.target.points.splice(hover.index, 1);
        hover = null;
        changed(true);
        return true;
      }
      return ['w', 'a', 's', 'd', 'e', 'm', ' '].includes(key);
    },

    draw(ctx, zoom) {
      if (!active) return;
      const px = 1 / zoom;
      if (showGrid && gridCanvas) {
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(gridCanvas, 0, 0, nav.cols * nav.cell, nav.rows * nav.cell);
        // Coordinate ruler every 50 px, labels every 100.
        ctx.lineWidth = px;
        ctx.font = `${10 * px}px monospace`;
        for (let x = 0; x <= world.size[0]; x += 50) {
          ctx.strokeStyle = x % 100 ? 'rgba(255,255,255,0.10)' : 'rgba(255,255,255,0.28)';
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, world.size[1]); ctx.stroke();
        }
        for (let y = 0; y <= world.size[1]; y += 50) {
          ctx.strokeStyle = y % 100 ? 'rgba(255,255,255,0.10)' : 'rgba(255,255,255,0.28)';
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(world.size[0], y); ctx.stroke();
        }
        ctx.fillStyle = '#ffffff';
        for (let x = 0; x <= world.size[0]; x += 100) {
          for (let y = 0; y <= world.size[1]; y += 100) ctx.fillText(`${x},${y}`, x + 2 * px, y + 10 * px);
        }
      }
      for (const [layer, style] of Object.entries(LAYERS)) {
        for (const poly of polysOf(layer)) {
          ctx.beginPath();
          poly.points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
          ctx.closePath();
          ctx.fillStyle = style.fill;
          ctx.fill();
          ctx.strokeStyle = style.color;
          ctx.lineWidth = 1.5 * px;
          ctx.setLineDash(layer === 'districts' || layer === 'zones' ? [6 * px, 4 * px] : []);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.fillStyle = style.color;
          for (const [x, y] of poly.points) ctx.fillRect(x - 3 * px, y - 3 * px, 6 * px, 6 * px);
          if (layer === 'occluders') {
            const xs = poly.points.map((p) => p[0]);
            ctx.strokeStyle = '#26e7f1';
            ctx.beginPath();
            ctx.moveTo(Math.min(...xs), poly.baseY);
            ctx.lineTo(Math.max(...xs), poly.baseY);
            ctx.stroke();
          }
          if (poly.name || poly.key) {
            ctx.font = `${11 * px}px monospace`;
            ctx.fillText(poly.name || poly.key, poly.points[0][0] + 4 * px, poly.points[0][1] - 4 * px);
          }
        }
      }
      ctx.fillStyle = '#ff7ab6';
      ctx.font = `${10 * px}px monospace`;
      for (const cat of cats()) {
        if (!cat.home) continue;
        ctx.fillRect(cat.home.x - 3 * px, cat.home.y - 3 * px, 6 * px, 6 * px);
        ctx.fillText(cat.data.name, cat.home.x + 5 * px, cat.home.y + 3 * px);
      }
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(world.spawn[0] - 4 * px, world.spawn[1] - 4 * px, 8 * px, 8 * px);
      ctx.fillStyle = '#ffd35a';
      for (const d of world.districts) if (d.spawn) ctx.fillRect(d.spawn[0] - 3 * px, d.spawn[1] - 3 * px, 6 * px, 6 * px);
      if (world.fountain) {
        ctx.strokeStyle = '#fff';
        ctx.strokeRect(world.fountain.x - 4 * px, world.fountain.y - 4 * px, 8 * px, 8 * px);
      }
      if (drawing?.points.length) {
        ctx.strokeStyle = '#fff';
        ctx.lineWidth = 1.5 * px;
        ctx.beginPath();
        drawing.points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
        ctx.stroke();
      }
      if (hover?.kind === 'vertex') {
        const [x, y] = hover.target.points[hover.index];
        ctx.strokeStyle = '#fff';
        ctx.strokeRect(x - 5 * px, y - 5 * px, 10 * px, 10 * px);
      }
    },
  };
}
