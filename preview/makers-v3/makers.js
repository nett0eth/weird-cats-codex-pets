// Weird Cats makers: holder gate + GIF Maker + PFP Maker. Data from makers-data.js, config in window.MK_CFG.
(() => {
  const M = window.MK, CFG = window.MK_CFG || {};
  const $ = (id) => document.getElementById(id);
  const pad = (n) => String(n).padStart(2, '0');
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const cache = new Map();
  const img = (src) => {
    if (!cache.has(src)) cache.set(src, new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; }));
    return cache.get(src);
  };
  const save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); };

  /* ================= holder gate ================= */
  // Sign-in = one free personal_sign. The server checks the signature, reads which Weird Cats the wallet
  // owns on Robinhood Chain and only ever serves the art of those tokens (api/makers.php).
  const API = CFG.api || 'api/makers.php';
  const artUrl = (id) => CFG.demo ? `assets/demo/${id}.png` : `${API}?a=art&id=${id}`;
  let TOKENS = [];
  const short = (a) => a.slice(0, 6) + '…' + a.slice(-4);
  const msg = (t, cls) => { const m = $('gateMsg'); m.textContent = t; m.className = 'gate-msg' + (cls ? ' ' + cls : ''); };
  const unlock = (addr, ids) => {
    TOKENS = ids.slice();
    document.body.classList.remove('locked');
    const chip = $('walletChip'); chip.hidden = false;
    chip.textContent = addr ? `${short(addr)} · ${ids.length} cat${ids.length === 1 ? '' : 's'}` : `Preview · ${ids.length} sample cats`;
    chip.title = addr ? 'Sign out' : 'Show the wallet step';
    start();
  };
  $('walletChip').addEventListener('click', async () => {
    if (CFG.demo) { document.body.classList.add('locked'); $('gate').scrollIntoView(); return; }
    try { await fetch(`${API}?a=logout`, { credentials: 'same-origin' }); } catch (e) { /* ignore */ }
    location.reload();
  });
  const api = async (a, body) => {
    const r = await fetch(`${API}?a=${a}`, body ? { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : { credentials: 'same-origin' });
    let j = {}; try { j = await r.json(); } catch (e) { /* ignore */ }
    if (!r.ok) throw new Error(j.error || `error ${r.status}`);
    return j;
  };
  const hexUtf8 = (t) => '0x' + Array.from(new TextEncoder().encode(t), (b) => b.toString(16).padStart(2, '0')).join('');
  const welcome = (j) => {
    if (j.tokens && j.tokens.length) { msg(`Welcome in. ${j.tokens.length} Weird Cat${j.tokens.length === 1 ? '' : 's'} found.`, 'ok'); setTimeout(() => unlock(j.address, j.tokens), 450); }
    else msg(`No Weird Cat in ${short(j.address)}. Try the wallet that holds it, or grab one on OpenSea.`, 'bad');
  };
  $('connect').addEventListener('click', async () => {
    const eth = window.ethereum;
    if (!eth) {
      const mobile = /Android|iPhone|iPad/i.test(navigator.userAgent);
      msg(mobile ? 'Open this page inside your wallet app’s browser (MetaMask, Rabby, Coinbase Wallet) to connect.' : 'No wallet found. Install MetaMask or Rabby, then reload.', 'bad');
      return;
    }
    let addr;
    try { [addr] = await eth.request({ method: 'eth_requestAccounts' }); } catch (e) { msg('Connection cancelled.', 'bad'); return; }
    if (!addr) return;
    if (CFG.demo) { welcome({ address: addr, tokens: CFG.demoIds }); return; }
    try {
      const { message } = await api('nonce');
      msg('Sign the message in your wallet. It is free: no transaction, no gas.');
      let signature;
      try { signature = await eth.request({ method: 'personal_sign', params: [hexUtf8(message), addr] }); } catch (e) { msg('Signature cancelled.', 'bad'); return; }
      msg('Checking your cats on Robinhood Chain…');
      welcome(await api('login', { address: addr, message, signature }));
    } catch (e) { msg(e.message && !/^error \d/.test(e.message) ? e.message : 'Could not reach the server right now. Try again in a minute.', 'bad'); }
  });
  if (CFG.demo) { $('demo').hidden = false; $('demo').addEventListener('click', () => unlock(null, CFG.demoIds)); }

  /* ================= holder cats ================= */
  // Each token PNG has a flat background. Flood-fill it from the edges to get a clean sprite for the GIF Maker,
  // and measure the head (same body template on every cat) for the PFP crop.
  const tok = new Map();
  const prep = (id) => {
    if (tok.has(id)) return tok.get(id);
    const job = img(artUrl(id)).then((art) => {
      if (!art) return null;
      const w = art.naturalWidth, h = art.naturalHeight, c = document.createElement('canvas'); c.width = w; c.height = h;
      const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(art, 0, 0);
      const im = x.getImageData(0, 0, w, h), d = im.data, R0 = d[0], G0 = d[1], B0 = d[2];
      const near = (i) => Math.abs(d[i] - R0) + Math.abs(d[i + 1] - G0) + Math.abs(d[i + 2] - B0) <= 6;
      const bgm = new Uint8Array(w * h), st = [];
      for (let i = 0; i < w; i++) st.push(i, (h - 1) * w + i); for (let j = 0; j < h; j++) st.push(j * w, j * w + w - 1);
      while (st.length) { const p = st.pop(); if (bgm[p] || !near(p * 4)) continue; bgm[p] = 1; const px = p % w;
        if (px > 0) st.push(p - 1); if (px < w - 1) st.push(p + 1); if (p >= w) st.push(p - w); if (p < w * (h - 1)) st.push(p + w); }
      let x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (let p = 0; p < w * h; p++) { if (bgm[p]) { d[p * 4 + 3] = 0; continue; } const px = p % w, py = (p - px) / w; if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py; }
      if (x1 < 0) { x0 = y0 = 0; x1 = w - 1; y1 = h - 1; }
      x.putImageData(im, 0, 0);
      const sp = document.createElement('canvas'); sp.width = x1 - x0 + 1; sp.height = y1 - y0 + 1; sp.getContext('2d').drawImage(c, x0, y0, sp.width, sp.height, 0, 0, sp.width, sp.height);
      // head = widest row in the band 190..430 px (of 800) above the feet
      const k = w / 800; let hl = x0, hr = x1, best = -1;
      for (let y = Math.max(0, Math.round(y1 - 430 * k)); y <= y1 - 190 * k; y++) { let l = -1, r = -1; for (let i = 0; i < w; i++) if (!bgm[y * w + i]) { if (l < 0) l = i; r = i; } if (l >= 0 && r - l > best) { best = r - l; hl = l; hr = r; } }
      const D = (hr - hl) / .78 * 1.2, cx = (hl + hr) / 2, cy = y1 - 320 * k;
      return { id, art, bg: `rgb(${R0},${G0},${B0})`, sprite: sp, sx: x0, sy: y0, crop: [cx - D / 2, cy - D / 2, D] };
    });
    tok.set(id, job); return job;
  };
  const catName = (id) => `Weird Cat #${id}`;

  /* ================= shared drawing ================= */
  const W = 1024;
  const wrap = (c, text, font, max) => {
    c.font = font; const out = []; let cur = '';
    for (const w of text.split(/\s+/).filter(Boolean)) { const t = cur ? cur + ' ' + w : w; if (c.measureText(t).width > max && cur) { out.push(cur); cur = w; } else cur = t; }
    if (cur) out.push(cur); return out;
  };
  // pixel caption: white Silkscreen, thin black outline, soft shadow, no box
  const caption = (c, text, y, fromBottom) => {
    text = text.trim().toUpperCase(); if (!text) return;
    let px = 72, ls;
    for (; px >= 32; px -= 4) { ls = wrap(c, text, `700 ${px}px Silkscreen`, W - 110); if (ls.length <= 2 && ls.every((l) => c.measureText(l).width <= W - 90)) break; }
    const lh = px * 1.12, y0 = fromBottom ? y - lh * (ls.length - 1) : y;
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'miter'; c.miterLimit = 2;
    ls.forEach((l, i) => {
      const yy = y0 + i * lh;
      c.save(); c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 16; c.shadowOffsetY = 5; c.lineWidth = Math.round(px * 0.22); c.strokeStyle = '#000'; c.strokeText(l, W / 2, yy); c.restore();
      c.fillStyle = '#fff'; c.fillText(l, W / 2, yy);
    });
  };
  const drawLogo = (c, logo) => { if (!logo) return; const w = 220, h = w * logo.height / logo.width; c.save(); c.shadowColor = 'rgba(0,0,0,.8)'; c.shadowOffsetY = 1; c.shadowBlur = 4; c.drawImage(logo, 30, 28, w, h); c.restore(); };
  const dragger = (el, wrapEl, onMove, onStart) => {
    let g0 = null;
    el.addEventListener('pointerdown', (e) => { e.preventDefault(); el.setPointerCapture(e.pointerId); g0 = { x: e.clientX, y: e.clientY, r: wrapEl.getBoundingClientRect(), s: onStart() }; });
    el.addEventListener('pointermove', (e) => { if (g0) onMove(g0.s, (e.clientX - g0.x) / g0.r.width, (e.clientY - g0.y) / g0.r.height); });
    const end = () => { g0 = null; }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  };

  /* ================= GIF maker ================= */
  // Every GIF is one 24-frame loop at 60 ms. Moves animate the holder's own cat in code.
  const N = 24, TICK = 60, TAU = Math.PI * 2;
  const MOVES = [
    ['hop', 'Hop'], ['vibe', 'Vibe'], ['float', 'Float'], ['shake', 'Rage'], ['zoom', 'Dramatic zoom'],
    ['drop', 'Drop in'], ['squad', 'Squad'],
  ];
  const ease = (t) => t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
  // pose of the front frame for move m at frame f: dx, dy (share of sprite h), sx, sy (scale), rot (rad), zoom
  const pose = (m, f) => {
    const t = f / N, p = { dx: 0, dy: 0, sx: 1, sy: 1, rot: 0, zoom: 1, shadow: 1 };
    if (m === 'hop') { const k = (f % 12) / 12, j = Math.sin(k * Math.PI); p.dy = -.2 * j; p.shadow = 1 - j * .6;
      if (k < .08 || k > .92) { p.sx = 1.08; p.sy = .92; } else { p.sx = .97; p.sy = 1.03; } }
    else if (m === 'vibe') { const s = Math.sin(t * TAU * 2); p.rot = s * .12; p.dy = -Math.abs(Math.cos(t * TAU * 2)) * .04; }
    else if (m === 'float') { const s = Math.sin(t * TAU); p.dy = -.1 - s * .07; p.shadow = .55 + s * .25; }
    else if (m === 'shake') { const r = Math.sin(f * 12.9898) * 43758.5453; const q = r - Math.floor(r); p.dx = (q - .5) * .07; p.dy = ((q * 7) % 1 - .5) * .04; p.sx = p.sy = 1 + (f % 6 < 3 ? .05 : 0); p.rage = true; }
    else if (m === 'zoom') { const k = Math.min(1, Math.max(0, (f - 4) / 6)); p.zoom = 1 + ease(k) * 1.15; }
    else if (m === 'drop') { if (f < 6) { const k = f / 6; p.dy = -1.6 * (1 - k * k); p.shadow = k; } else if (f < 9) { p.sx = [1.16, 1.06, .98][f - 6]; p.sy = [.84, .95, 1.03][f - 6]; } }
    return p;
  };
  // animated pixel backgrounds, drawn on a 128 grid and scaled up so they match the sprites
  const PX = 128, bgc = document.createElement('canvas'); bgc.width = bgc.height = PX; const bx = bgc.getContext('2d');
  const R = (n) => { const r = Math.sin(n * 91.345 + 7.13) * 43758.5453; return r - Math.floor(r); };
  const RAIN = ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff'];
  const ANIM = {
    pump: { label: 'Pump (animated)', draw: (f, dump) => {
      bx.fillStyle = '#07110b'; bx.fillRect(0, 0, PX, PX);
      bx.fillStyle = dump ? '#1d0b0b' : '#0d1f14'; for (let y = 8; y < PX; y += 16) bx.fillRect(0, y, PX, 1);
      const off = f * 2; // 24 frames x 2 px = 48 = 6 candles of 8 px: seamless
      for (let i = -1; i < 18; i++) {
        const x = i * 8 - (off % 8), id = ((i + Math.floor(off / 8)) % 6 + 6) % 6, xc = x / PX;
        const base = (dump ? 30 + xc * 70 : 100 - xc * 70) + R(id) * 10 - 5, up = dump ? R(id + 3) > .7 : R(id + 3) > .25;
        const h = 5 + R(id + 9) * 10, y = Math.round(base - (up ? h : 0));
        bx.fillStyle = up ? '#00d26a' : '#ff453a'; bx.fillRect(x + 2, y - 3, 1, h + 6); bx.fillRect(x + 1, y, 3, Math.round(h));
      }
    } },
    dump: { label: 'Dump (animated)', draw: (f) => ANIM.pump.draw(f, true) },
    burst: { label: 'Sunburst (animated)', draw: (f) => {
      const cols = ['#ffe900', '#ff9f0a'], a0 = f / N * (TAU / 6);
      for (let y = 0; y < PX; y++) for (let x = 0; x < PX; x++) {
        const a = Math.atan2(y - 74, x - 64) + Math.PI - a0, k = Math.floor((a / TAU) * 12 + 12) % 2;
        bx.fillStyle = cols[k]; bx.fillRect(x, y, 1, 1);
      }
    } },
    space: { label: 'Space (animated)', draw: (f) => {
      bx.fillStyle = '#05070d'; bx.fillRect(0, 0, PX, PX);
      for (let i = 0; i < 96; i++) { const sp = 1 + Math.floor(R(i) * 3), x = ((R(i + 50) * 32 + (i % 4) * 32 - f * sp * 32 / N) % PX + PX) % PX, y = R(i + 99) * PX;
        bx.fillStyle = sp === 3 ? '#ffffff' : sp === 2 ? '#9fb4d8' : '#4a5a7a'; bx.fillRect(Math.floor(x), Math.floor(y), 1, 1); }
    } },
    grid: { label: 'Synthwave (animated)', draw: (f) => {
      const g = bx.createLinearGradient(0, 0, 0, 70); g.addColorStop(0, '#061028'); g.addColorStop(1, '#123a7a'); bx.fillStyle = g; bx.fillRect(0, 0, PX, 70);
      bx.fillStyle = '#ff9f0a'; for (let y = 0; y < 26; y++) { const w = Math.round(Math.sqrt(26 * 26 - (26 - y) ** 2)); if (y % 5 === 4 && y > 12) continue; bx.fillRect(64 - w, 44 + y, w * 2, 1); }
      bx.fillStyle = '#ffe900'; for (let y = 0; y < 12; y++) { const w = Math.round(Math.sqrt(26 * 26 - (26 - y) ** 2)); bx.fillRect(64 - w, 44 + y, w * 2, 1); }
      bx.fillStyle = '#050a18'; bx.fillRect(0, 70, PX, PX - 70);
      bx.fillStyle = '#00eadb'; for (let i = -12; i <= 12; i++) { bx.beginPath(); bx.moveTo(64 + i * 2, 70); bx.lineTo(64 + i * 22, PX); bx.lineWidth = 1; bx.strokeStyle = '#00eadb'; bx.stroke(); }
      for (let k = 0; k < 6; k++) { const t = ((k + f / N) / 6), y = 70 + Math.round((PX - 70) * t * t); bx.fillRect(0, y, PX, 1); }
      bx.fillRect(0, 70, PX, 1);
    } },
    matrix: { label: 'Code rain (animated)', draw: (f) => {
      bx.fillStyle = '#020a04'; bx.fillRect(0, 0, PX, PX);
      for (let c = 0; c < 32; c++) { const sp = 1 + Math.floor(R(c) * 2), head = Math.floor((R(c + 7) * PX + f * sp * (PX / N)) % PX);
        for (let k = 0; k < 18; k++) { const y = (head - k * 4 + PX * 2) % PX; bx.fillStyle = k === 0 ? '#d8ffd8' : k < 5 ? '#64ff00' : '#1f7a1f'; if (R(c * 31 + k + Math.floor(f / 3) % 8) > .2) bx.fillRect(c * 4 + 1, y, 2, 3); } }
    } },
    confetti: { label: 'Confetti (animated)', draw: (f) => {
      bx.fillStyle = '#0c0d0f'; bx.fillRect(0, 0, PX, PX);
      for (let i = 0; i < 120; i++) { const sp = 1 + Math.floor(R(i) * 2), y = (R(i + 3) * PX + f * sp * (PX / N)) % PX, x = (R(i + 8) * PX + Math.sin((f / N) * TAU + i) * 2 + PX) % PX;
        bx.fillStyle = RAIN[i % RAIN.length]; bx.fillRect(Math.floor(x), Math.floor(y), (i + f) % 4 < 2 ? 2 : 1, (i + f) % 4 < 2 ? 1 : 2); }
    } },
  };
  const PALS = [{ color: '#0c0d0f', label: 'Charcoal' }, { color: '#2f4872', label: 'Navy' }, { color: '#2d67ad', label: 'Blue' }, { color: '#ffe900', label: 'Yellow' }, { color: '#00d26a', label: 'Green screen' }];
  const GBGS = [{ up: true, label: 'Your image' }, { own: true, label: 'Your cat\u2019s background' },
    ...['pump', 'dump', 'burst', 'space', 'grid', 'matrix', 'confetti'].map((k) => ({ anim: k, label: ANIM[k].label })),
    ...M.stages.map((s) => ({ src: `assets/stages/${s.slug}.png`, thumb: `assets/thumbs/stage-${s.slug}.webp`, label: s.label })), ...PALS];
  const animThumb = (k) => { ANIM[k].draw(6); return bgc.toDataURL(); };
  const CAPS = [['gm', 'from the floor'], ['me checking the floor', 'every 4 minutes'], ['holding', 'like it owes me money'], ['not selling', 'not even for 100x'], ['wen reveal', 'soon. trust the cat']];
  const gs = { pet: 0, move: 'hop', bg: 1, x: 0, y: 0, size: 64, mark: true, t1: CAPS[0][0], t2: CAPS[0][1], up: null };
  const gcv = $('gcv'), gg = gcv.getContext('2d');
  let gcur = null, gframe = 0, gtimer = 0, gtok = 0;
  const gbox = (size) => {
    const sp = gcur && gcur.t ? gcur.t.sprite : { width: 1, height: 1 };
    const floor = (gs.t2.trim() ? W - 150 : W - 40) + gs.y * W, w = Math.round(W * (size || gs.size) / 100 * .62), h = Math.round(w * sp.height / sp.width), cx = W / 2 + gs.x * W;
    return { l: cx - w / 2, t: floor - h, w, h, cx, floor };
  };
  // one sprite, anchored at its feet
  const sprite = (c, sp, bxx, p) => {
    const w = bxx.w * p.sx, h = bxx.h * p.sy, fx = bxx.cx + p.dx * bxx.h, fy = bxx.floor + p.dy * bxx.h;
    if (p.shadow > 0) { c.save(); c.globalAlpha = .3 * p.shadow; c.fillStyle = '#000'; c.beginPath(); c.ellipse(bxx.cx + p.dx * bxx.h, bxx.floor, bxx.w * .4 * (.5 + p.shadow / 2), bxx.w * .035, 0, 0, TAU); c.fill(); c.restore(); }
    c.save(); c.translate(fx, fy); if (p.rot) c.rotate(p.rot);
    c.drawImage(sp, Math.round(-w / 2), Math.round(-h), Math.round(w), Math.round(h));
    c.restore();
  };
  const gpaint = (c, f) => {
    if (!gcur) return;
    f = ((f % N) + N) % N;
    const b = GBGS[gs.bg], bi = gcur.bg, m = gs.move, p = pose(m, f);
    c.save(); c.clearRect(0, 0, W, W);
    if (p.zoom > 1) { const b0 = gbox(), hy = b0.t + b0.h * .38; c.translate(b0.cx, hy); c.scale(p.zoom, p.zoom); c.translate(-b0.cx, -hy); }
    if (b.anim) { ANIM[b.anim].draw(f); c.imageSmoothingEnabled = false; c.drawImage(bgc, 0, 0, W, W); }
    else if (bi) { const s = Math.max(W / bi.width, W / bi.height); c.imageSmoothingEnabled = true; c.drawImage(bi, (W - bi.width * s) / 2, (W - bi.height * s) / 2, bi.width * s, bi.height * s); }
    else { c.fillStyle = b.own ? gcur.t.bg : b.color || '#0c0d0f'; c.fillRect(0, 0, W, W); }
    if (p.rage) { c.fillStyle = f % 6 < 3 ? 'rgba(255,40,30,.28)' : 'rgba(255,40,30,.12)'; c.fillRect(0, 0, W, W); }
    c.imageSmoothingEnabled = false;
    if (gcur.t) {
      const sp = gcur.t.sprite;
      if (m === 'squad') {
        const s = gs.size * .8;
        [-1, 0, 1].forEach((k, i) => { const b0 = gbox(s); b0.cx += k * b0.w * 1.02; b0.floor -= (k === 0 ? 0 : b0.h * .06); sprite(c, sp, b0, pose('hop', f + i * 4)); });
      } else sprite(c, sp, gbox(), p);
    }
    c.restore();
    c.imageSmoothingEnabled = true;
    caption(c, gs.t1, gs.mark ? 196 : 104, false);
    caption(c, gs.t2, W - 80, true);
    if (gs.mark) drawLogo(c, gcur.logo);
  };
  const gplace = () => { const b = gbox(), d = $('gdrag'); Object.assign(d.style, { left: b.l / W * 100 + '%', top: b.t / W * 100 + '%', width: b.w / W * 100 + '%', height: b.h / W * 100 + '%' }); };
  const gload = async () => {
    const my = ++gtok, b = GBGS[gs.bg];
    const [t, bg, logo] = await Promise.all([prep(TOKENS[gs.pet]), b.up ? gs.up : b.src ? img(b.src) : null, img('assets/logo.png')]);
    if (my !== gtok) return;
    gcur = { t, bg, logo }; gframe = 0; gpaint(gg, 0); gplace();
    clearInterval(gtimer); gtimer = setInterval(() => { gframe++; gpaint(gg, gframe); }, TICK);
  };
  const grepaint = () => { gpaint(gg, gframe); gplace(); };
  $('gmoves').innerHTML = MOVES.map(([k, l]) => `<button type="button" data-move="${k}" aria-pressed="false">${l}</button>`).join('');
  $('gbgs').innerHTML = GBGS.map((b, i) => b.up ? `<button type="button" class="up" data-i="${i}">Your image</button>`
    : `<button type="button" role="option" data-i="${i}" title="${esc(b.label)}" aria-label="${esc(b.label)}" class="${b.anim ? 'anim' : b.own ? 'own' : ''}" style="${b.anim ? `background-image:url('${animThumb(b.anim)}');image-rendering:pixelated` : b.thumb ? `background-image:url('${b.thumb}')` : b.own ? '' : `background:${b.color}`}"></button>`).join('');
  const gsync = () => {
    $('gpets').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === gs.pet)));
    $('gbgs').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === gs.bg)));
    $('gmoves').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.move === gs.move)));
    $('gpetName').textContent = catName(TOKENS[gs.pet]); $('gbgName').textContent = GBGS[gs.bg].label;
    prep(TOKENS[gs.pet]).then((t) => { const o = $('gbgs').querySelector('.own'); if (o && t) o.style.background = t.bg; });
    $('gt1').value = gs.t1; $('gt2').value = gs.t2; $('gmark').checked = gs.mark; $('gsize').value = gs.size;
    gload();
  };
  $('gpets').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { gs.pet = +b.dataset.i; gsync(); } });
  $('gmoves').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { gs.move = b.dataset.move; gsync(); } });
  $('gbgs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; if (GBGS[+b.dataset.i].up) { $('gup').click(); return; } gs.bg = +b.dataset.i; gsync(); });
  $('gup').addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0]; if (!f) return;
    const i = new Image(); i.onload = () => { gs.up = i; gs.bg = 0; $('gbgs').querySelector('.up').style.backgroundImage = `url('${i.src}')`; gsync(); }; i.src = URL.createObjectURL(f); e.target.value = '';
  });
  $('gt1').addEventListener('input', (e) => { gs.t1 = e.target.value; grepaint(); });
  $('gt2').addEventListener('input', (e) => { gs.t2 = e.target.value; grepaint(); });
  $('gmark').addEventListener('change', (e) => { gs.mark = e.target.checked; grepaint(); });
  $('gsize').addEventListener('input', (e) => { gs.size = +e.target.value; grepaint(); });
  $('greset').addEventListener('click', () => { gs.x = gs.y = 0; gs.size = 64; gsync(); });
  let ck = 0;
  $('gshuffle').addEventListener('click', () => {
    gs.pet = Math.floor(Math.random() * TOKENS.length); gs.move = MOVES[Math.floor(Math.random() * MOVES.length)][0];
    gs.bg = 1 + Math.floor(Math.random() * (GBGS.length - 1)); gs.x = gs.y = 0; ck = (ck + 1) % CAPS.length; [gs.t1, gs.t2] = CAPS[ck]; gsync();
  });
  const cl = (v) => Math.max(-.6, Math.min(.6, v));
  dragger($('gdrag'), gcv.parentElement, (s, dx, dy) => { gs.x = cl(s.x + dx); gs.y = cl(s.y + dy); grepaint(); }, () => ({ x: gs.x, y: gs.y }));

  const encodeGif = (frames, w, h, delayCs) => {
    // palette: median cut over a 15-bit histogram of every frame
    const cnt = new Uint32Array(32768);
    for (const d of frames) for (let i = 0; i < d.length; i += 4) cnt[(d[i] >> 3) << 10 | (d[i + 1] >> 3) << 5 | d[i + 2] >> 3]++;
    const cols = []; for (let k = 0; k < 32768; k++) if (cnt[k]) cols.push(k);
    const ch = (k, s) => (k >> s) & 31;
    let boxes = [cols];
    while (boxes.length < 256) {
      let bi = -1, br = 0, bs = 0;
      boxes.forEach((b, i) => { if (b.length < 2) return; for (const s of [10, 5, 0]) { let lo = 31, hi = 0; for (const k of b) { const v = ch(k, s); if (v < lo) lo = v; if (v > hi) hi = v; } const r = (hi - lo) * Math.sqrt(b.length); if (r > br) { br = r; bi = i; bs = s; } } });
      if (bi < 0) break;
      const b = boxes[bi].sort((p, q) => ch(p, bs) - ch(q, bs)); let tot = 0; for (const k of b) tot += cnt[k];
      let acc = 0, cut = 1; for (let i = 0; i < b.length - 1; i++) { acc += cnt[b[i]]; if (acc >= tot / 2) { cut = i + 1; break; } }
      boxes.splice(bi, 1, b.slice(0, cut), b.slice(cut));
    }
    const pal = new Uint8Array(768), lut = new Int16Array(32768).fill(-1);
    boxes.forEach((b, i) => { let r = 0, gg = 0, bl = 0, t = 0; for (const k of b) { const n = cnt[k]; r += ch(k, 10) * n; gg += ch(k, 5) * n; bl += ch(k, 0) * n; t += n; lut[k] = i; }
      pal[i * 3] = Math.round(r / t * 8.226); pal[i * 3 + 1] = Math.round(gg / t * 8.226); pal[i * 3 + 2] = Math.round(bl / t * 8.226); });
    const out = []; const u16 = (v) => out.push(v & 255, v >> 8);
    out.push(71, 73, 70, 56, 57, 97); u16(w); u16(h); out.push(0xf7, 0, 0); for (const v of pal) out.push(v);
    out.push(0x21, 0xff, 11, 78, 69, 84, 83, 67, 65, 80, 69, 50, 46, 48, 3, 1, 0, 0, 0);
    for (const d of frames) {
      out.push(0x21, 0xf9, 4, 0); u16(delayCs); out.push(0, 0, 0x2c); u16(0); u16(0); u16(w); u16(h); out.push(0, 8);
      const n = w * h, buf = []; let acc = 0, bits = 0, size = 9, next = 258; const dict = new Map();
      const emit = (c) => { acc |= c << bits; bits += size; while (bits >= 8) { buf.push(acc & 255); acc >>>= 8; bits -= 8; } };
      const px = (i) => lut[(d[i * 4] >> 3) << 10 | (d[i * 4 + 1] >> 3) << 5 | d[i * 4 + 2] >> 3];
      emit(256); let p = px(0);
      for (let i = 1; i < n; i++) {
        const k = px(i), key = p << 8 | k, hit = dict.get(key);
        if (hit !== undefined) { p = hit; continue; }
        emit(p);
        if (next === 4096) { emit(256); dict.clear(); next = 258; size = 9; } else { if (next >= (1 << size)) size++; dict.set(key, next++); }
        p = k;
      }
      emit(p); emit(257); if (bits > 0) buf.push(acc & 255);
      for (let i = 0; i < buf.length; i += 255) { const c = buf.slice(i, i + 255); out.push(c.length); for (const v of c) out.push(v); }
      out.push(0);
    }
    out.push(0x3b);
    return new Blob([new Uint8Array(out)], { type: 'image/gif' });
  };

  $('gdl').addEventListener('click', async () => {
    await gload();
    const btn = $('gdl'); btn.disabled = true; $('gdlText').textContent = 'Building GIF…';
    await new Promise((r) => setTimeout(r, 30));
    const G = 1024, oc = document.createElement('canvas'); oc.width = oc.height = G;
    const c = oc.getContext('2d', { willReadFrequently: true }); c.setTransform(G / W, 0, 0, G / W, 0, 0);
    const frames = [];
    for (let f = 0; f < N; f++) { c.setTransform(G / W, 0, 0, G / W, 0, 0); gpaint(c, f); frames.push(c.getImageData(0, 0, G, G).data); }
    const gb = encodeGif(frames, G, G, Math.round(TICK / 10));
    save(gb, `weirdcat-${TOKENS[gs.pet]}-${gs.move}.gif`);
    $('gnote').textContent = `Saved · ${(gb.size / 1048576).toFixed(1)} MB. Post it and tag @weirdcats_nft.`;
    btn.disabled = false; $('gdlText').textContent = 'Download GIF';
  });

  /* ================= PFP maker ================= */
  // the holder's own token, cropped to a bust, always on its own NFT background
  const ps = { cat: 0, ring: 'rainbow', zoom: 100, x: 0, y: 0, round: true };
  const pcv = $('pcv'), pg = pcv.getContext('2d');
  let pcur = null, ptok = 0;
  // pixel ring drawn on a 128 grid so it matches the art's pixel size
  const ringCanvas = (() => {
    const out = {};
    const make = (kind) => {
      const G = 128, c = document.createElement('canvas'); c.width = c.height = G; const x = c.getContext('2d');
      const R = G / 2, rin = R - 4, cx = R - .5;
      for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
        const d = Math.hypot(i - cx, j - cx); if (d < rin || d > R - .2) continue;
        if (kind === 'white') x.fillStyle = d > R - 1.4 ? '#000' : '#f6f7f5';
        else { const a = (Math.atan2(j - cx, i - cx) + Math.PI) / (2 * Math.PI); x.fillStyle = d > R - 1.4 ? '#000' : RAIN[Math.floor(a * 24) % RAIN.length]; }
        x.fillRect(i, j, 1, 1);
      }
      return c;
    };
    return (k) => out[k] || (out[k] = make(k));
  })();
  const ppaint = (c, roundOut) => {
    if (!pcur) return;
    const t = pcur, [cx0, cy0, D0] = t.crop, z = ps.zoom / 100;
    c.clearRect(0, 0, W, W);
    c.save();
    if (roundOut) { c.beginPath(); c.arc(W / 2, W / 2, W / 2, 0, Math.PI * 2); c.clip(); }
    c.fillStyle = t.bg; c.fillRect(0, 0, W, W);
    if (ps.ring === 'glow') { const gr = c.createRadialGradient(W / 2, W * .42, W * .05, W / 2, W * .45, W * .55); gr.addColorStop(0, 'rgba(255,255,255,.28)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, W, W); }
    // crop square (cx0, cy0, D0) of the token art maps to the full canvas at zoom 1
    const s = W / D0 * z, ox = W / 2 - (cx0 + D0 / 2) * s + ps.x * W, oy = W / 2 - (cy0 + D0 / 2) * s + ps.y * W;
    c.imageSmoothingEnabled = false;
    // keyed cat over its own flat background colour (so the glow sits behind the cat)
    c.drawImage(t.sprite, Math.round(ox + t.sx * s), Math.round(oy + t.sy * s), Math.round(t.sprite.width * s), Math.round(t.sprite.height * s));
    if (ps.ring === 'rainbow' || ps.ring === 'white') c.drawImage(ringCanvas(ps.ring), 0, 0, W, W);
    c.restore();
  };
  const pload = async () => {
    const my = ++ptok, t = await prep(TOKENS[ps.cat]); if (my !== ptok || !t) return;
    pcur = t; ppaint(pg);
  };
  const psync = () => {
    $('pcats').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === ps.cat)));
    $('prings').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.ring === ps.ring)));
    $('pcatName').textContent = catName(TOKENS[ps.cat]);
    $('pzoom').value = ps.zoom; $('pwrap').classList.toggle('round', ps.round); $('pshape').setAttribute('aria-pressed', String(ps.round));
    pload();
  };
  $('pcats').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { ps.cat = +b.dataset.i; ps.x = ps.y = 0; ps.zoom = 100; psync(); } });
  $('prings').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { ps.ring = b.dataset.ring; psync(); } });
  $('pzoom').addEventListener('input', (e) => { ps.zoom = +e.target.value; ppaint(pg); });
  $('preset').addEventListener('click', () => { ps.x = ps.y = 0; ps.zoom = 100; psync(); });
  $('pshape').addEventListener('click', () => { ps.round = !ps.round; psync(); });
  dragger($('pdrag'), pcv.parentElement, (s, dx, dy) => { ps.x = Math.max(-.5, Math.min(.5, s.x + dx)); ps.y = Math.max(-.5, Math.min(.5, s.y + dy)); ppaint(pg); }, () => ({ x: ps.x, y: ps.y }));
  const pexport = (round) => {
    const oc = document.createElement('canvas'); oc.width = oc.height = W; ppaint(oc.getContext('2d'), round);
    oc.toBlob((b) => save(b, `weirdcat-${TOKENS[ps.cat]}-pfp${round ? '-round' : ''}.png`), 'image/png');
  };
  $('pdl').addEventListener('click', () => pexport(false));
  $('pdlc').addEventListener('click', () => pexport(true));

  /* ================= tabs + boot ================= */
  const tab = (t) => {
    document.querySelectorAll('.tabs button').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.tab === t)));
    document.querySelectorAll('[data-panel]').forEach((p) => { p.hidden = p.dataset.panel !== t; });
  };
  document.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', (e) => { if (b.tagName === 'A') e.preventDefault(); tab(b.dataset.tab); if (b.tagName === 'A') $('makers').scrollIntoView(); }));
  let started = false;
  function start() {
    if (started) return; started = true;
    const pick = TOKENS.map((id, i) => `<button type="button" role="option" data-i="${i}" title="${catName(id)}"><img src="${artUrl(id)}" alt="${catName(id)}" width="800" height="800" loading="lazy"><b>#${id}</b></button>`).join('');
    $('gpets').innerHTML = pick; $('pcats').innerHTML = pick;
    tab(location.hash === '#pfp' ? 'pfp' : 'gif');
    (document.fonts && document.fonts.load ? document.fonts.load('700 72px Silkscreen') : Promise.resolve()).then(() => { gsync(); psync(); }, () => { gsync(); psync(); });
  }
  if (CFG.demo && CFG.autoOpen) unlock(null, CFG.demoIds);
  else if (!CFG.demo) api('me').then((j) => { if (j.tokens && j.tokens.length) unlock(j.address, j.tokens); }, () => { /* not signed in yet */ });
})();
