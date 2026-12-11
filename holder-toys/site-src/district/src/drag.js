// Draggable panels: grab a panel by its handle and drop it anywhere, so it
// never has to sit on top of the cat you are looking at. Works with mouse and
// touch; the spot is remembered separately for wide and narrow layouts (a
// desktop position makes no sense on a phone); double-click the handle to put
// it back.

const KEY = 'weird-cats-district:panel:';
const KEEP_VISIBLE = 64; // px of the panel that always stays on screen
const layout = () => (window.innerWidth <= 820 ? 'narrow' : 'wide');
const PROPS = ['left', 'top', 'right', 'bottom', 'transform', 'width'];

export function makeDraggable(panel, handle, name) {
  handle.classList.add('drag-handle');
  handle.style.touchAction = 'none';
  let drag = null;
  let pending = null; // saved spot waiting for the panel to be shown (hidden panels measure 0 × 0)
  let current = layout();
  const storageKey = () => `${KEY}${name}:${current}`;

  const place = (left, top, save = false) => {
    const { width } = panel.getBoundingClientRect();
    if (!width) { pending = [left, top]; return; }
    const x = Math.min(window.innerWidth - KEEP_VISIBLE, Math.max(KEEP_VISIBLE - width, left));
    const y = Math.min(window.innerHeight - 40, Math.max(0, top));
    // Pin the width too: on phones the card is stretched between left and right.
    Object.assign(panel.style, { left: `${x}px`, top: `${y}px`, right: 'auto', bottom: 'auto', transform: 'none', width: `${width}px` });
    panel.dataset.moved = 'true';
    if (save) try { localStorage.setItem(storageKey(), JSON.stringify([x, y])); } catch { /* private mode */ }
  };
  const clear = () => {
    for (const prop of PROPS) panel.style.removeProperty(prop);
    delete panel.dataset.moved;
  };
  const restore = () => {
    clear();
    pending = null;
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey()));
      if (Array.isArray(saved)) place(saved[0], saved[1]);
    } catch { /* nothing saved */ }
  };
  restore();
  // Apply a saved spot the moment the panel is actually shown.
  new MutationObserver(() => {
    if (panel.hidden || !pending) return;
    const [left, top] = pending;
    pending = null;
    place(left, top); // measuring forces layout, so the size is already real
  }).observe(panel, { attributes: true, attributeFilter: ['hidden'] });

  handle.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || event.target.closest('button, a, input, select, textarea')) return;
    const rect = panel.getBoundingClientRect();
    drag = { id: event.pointerId, dx: event.clientX - rect.left, dy: event.clientY - rect.top };
    try { handle.setPointerCapture(event.pointerId); } catch { /* pointer already gone */ }
    panel.classList.add('is-dragging');
    event.preventDefault();
  });
  handle.addEventListener('pointermove', (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    place(event.clientX - drag.dx, event.clientY - drag.dy);
  });
  const end = (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    drag = null;
    panel.classList.remove('is-dragging');
    const rect = panel.getBoundingClientRect();
    place(rect.left, rect.top, true);
  };
  handle.addEventListener('pointerup', end);
  handle.addEventListener('pointercancel', end);
  handle.addEventListener('dblclick', () => {
    clear();
    try { localStorage.removeItem(storageKey()); } catch { /* private mode */ }
  });
  window.addEventListener('resize', () => {
    if (layout() !== current) { current = layout(); restore(); return; }
    if (panel.dataset.moved !== 'true' || panel.hidden) return;
    const rect = panel.getBoundingClientRect();
    place(rect.left, rect.top);
  });
}
