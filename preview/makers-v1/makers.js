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
  const KEY = 'wc-makers-holder';
  const short = (a) => a.slice(0, 6) + '…' + a.slice(-4);
  const msg = (t, cls) => { const m = $('gateMsg'); m.textContent = t; m.className = 'gate-msg' + (cls ? ' ' + cls : ''); };
  const unlock = (addr, n) => {
    document.body.classList.remove('locked');
    const chip = $('walletChip'); chip.hidden = false; chip.textContent = addr ? `${short(addr)} · ${n} cat${n === 1 ? '' : 's'}` : 'Preview \u00b7 wallet step';
    chip.title = 'Disconnect';
    start();
  };
  $('walletChip').addEventListener('click', () => { if (CFG.demo && CFG.autoOpen) { document.body.classList.add('locked'); $('gate').scrollIntoView(); return; } try { sessionStorage.removeItem(KEY); } catch (e) { /* ignore */ } location.reload(); });
  const balanceVia = async (addr) => {
    // 1) site proxy (PHP on weirdcats.xyz), 2) public RPC straight from the browser
    try {
      const r = await fetch(CFG.proxy, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ address: addr }) });
      if (r.ok) { const j = await r.json(); if (typeof j.count === 'number') return j.count; }
    } catch (e) { /* fall through */ }
    const data = '0x70a08231' + addr.toLowerCase().replace(/^0x/, '').padStart(64, '0');
    const r = await fetch(CFG.rpc, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_call', params: [{ to: CFG.contract, data }, 'latest'] }) });
    const j = await r.json(); if (!j.result) throw new Error('rpc');
    return parseInt(j.result, 16);
  };
  const check = async (addr) => {
    msg('Checking your wallet on Robinhood Chain…');
    let n;
    try { n = await balanceVia(addr); } catch (e) { msg('Could not reach Robinhood Chain right now. Try again in a minute.', 'bad'); return; }
    if (n > 0) { try { sessionStorage.setItem(KEY, JSON.stringify({ addr, n, t: Date.now() })); } catch (e) { /* ignore */ } msg(`Welcome in. ${n} Weird Cat${n === 1 ? '' : 's'} found.`, 'ok'); setTimeout(() => unlock(addr, n), 500); }
    else msg(`No Weird Cat in ${short(addr)}. Try the wallet that holds it, or grab one on OpenSea.`, 'bad');
  };
  $('connect').addEventListener('click', async () => {
    const eth = window.ethereum;
    if (!eth) {
      const mobile = /Android|iPhone|iPad/i.test(navigator.userAgent);
      msg(mobile ? 'Open this page inside your wallet app’s browser (MetaMask, Rabby, Coinbase Wallet) to connect.' : 'No wallet found. Install MetaMask or Rabby, then reload.', 'bad');
      return;
    }
    try {
      const [addr] = await eth.request({ method: 'eth_requestAccounts' });
      if (addr) check(addr);
    } catch (e) { msg('Connection cancelled.', 'bad'); }
  });
  if (CFG.demo) { $('demo').hidden = false; $('demo').addEventListener('click', () => unlock(null, 0)); }
  // preview build: open straight into the makers; the gate is shown again from the top-bar chip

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
  const MOVES = { hop: { n: 8, ms: 90 }, think: { n: 6, ms: 160 }, busy: { n: 6, ms: 150 } };
  const HOP = [0, .05, .12, .17, .19, .17, .12, .05];          // jump height, share of sprite height
  const SQ = [[1.08, .92], [1, 1], [.97, 1.03], [1, 1], [1, 1], [1, 1], [.98, 1.02], [1.04, .96]];
  const PALS = [{ color: '#0c0d0f', label: 'Charcoal' }, { color: '#2f4872', label: 'Navy' }, { color: '#2d67ad', label: 'Blue' }, { color: '#ffe900', label: 'Yellow' }, { color: '#00d26a', label: 'Green screen' }];
  const GBGS = [{ up: true, label: 'Your image' }, ...M.stages.map((s) => ({ src: `assets/stages/${s.slug}.png`, thumb: `assets/thumbs/stage-${s.slug}.webp`, label: s.label })), ...PALS];
  const CAPS = [['gm', 'from the floor'], ['me checking the floor', 'every 4 minutes'], ['holding', 'like it owes me money'], ['not selling', 'not even for 100x'], ['wen reveal', 'soon. trust the cat']];
  const gs = { pet: Math.max(0, M.pets.findIndex((p) => p.slug === 'glitch')), move: 'hop', bg: 1, x: 0, y: 0, size: 64, mark: true, t1: CAPS[0][0], t2: CAPS[0][1], up: null };
  const gcv = $('gcv'), gg = gcv.getContext('2d');
  let gcur = null, gframe = 0, gtimer = 0, gtok = 0;
  const gbox = () => {
    const floor = (gs.t2.trim() ? W - 150 : W - 40) + gs.y * W, w = Math.round(W * gs.size / 100 * .8), h = Math.round(w * 208 / 192), cx = W / 2 + gs.x * W;
    return { l: cx - w / 2, t: floor - h * .97, w, h, cx, floor };
  };
  const gpaint = (c, f) => {
    if (!gcur) return;
    const b = GBGS[gs.bg], bi = gcur.bg;
    c.clearRect(0, 0, W, W);
    if (bi) { const s = Math.max(W / bi.width, W / bi.height); c.imageSmoothingEnabled = true; c.drawImage(bi, (W - bi.width * s) / 2, (W - bi.height * s) / 2, bi.width * s, bi.height * s); }
    else { c.fillStyle = b.color || '#0c0d0f'; c.fillRect(0, 0, W, W); }
    const bx = gbox(); c.imageSmoothingEnabled = false;
    if (gs.move === 'hop' && gcur.ch) {
      const k = f % 8, [sx, sy] = SQ[k], w = bx.w * sx, h = bx.h * sy, lift = HOP[k] * bx.h;
      // ground shadow
      c.save(); c.globalAlpha = .28 - HOP[k] * .7; c.fillStyle = '#000'; c.beginPath(); c.ellipse(bx.cx, bx.floor - bx.h * .03, bx.w * (.36 - HOP[k] * .5), bx.h * .035, 0, 0, Math.PI * 2); c.fill(); c.restore();
      c.drawImage(gcur.ch, 0, 0, 192, 208, Math.round(bx.cx - w / 2), Math.round(bx.floor - h * .97 - lift), Math.round(w), Math.round(h));
    } else if (gcur.ch) {
      const n = MOVES[gs.move].n; c.drawImage(gcur.ch, (f % n) * 192, 0, 192, 208, Math.round(bx.l), Math.round(bx.t), bx.w, bx.h);
    }
    c.imageSmoothingEnabled = true;
    caption(c, gs.t1, gs.mark ? 196 : 104, false);
    caption(c, gs.t2, W - 80, true);
    if (gs.mark) drawLogo(c, gcur.logo);
  };
  const gplace = () => { const b = gbox(), d = $('gdrag'); Object.assign(d.style, { left: b.l / W * 100 + '%', top: b.t / W * 100 + '%', width: b.w / W * 100 + '%', height: b.h / W * 100 + '%' }); };
  const gload = async () => {
    const my = ++gtok, b = GBGS[gs.bg], slug = M.pets[gs.pet].slug;
    const chSrc = gs.move === 'hop' ? `assets/pets/${slug}.png` : `assets/pets/${slug}-${gs.move}.png`;
    const [ch, bg, logo] = await Promise.all([img(chSrc), b.up ? gs.up : b.src ? img(b.src) : null, img('assets/logo.png')]);
    if (my !== gtok) return;
    gcur = { ch, bg, logo }; gframe = 0; gpaint(gg, 0); gplace();
    clearInterval(gtimer); gtimer = setInterval(() => { gframe++; gpaint(gg, gframe); }, MOVES[gs.move].ms);
  };
  const grepaint = () => { gpaint(gg, gframe); gplace(); };
  $('gpets').innerHTML = M.pets.map((p, i) => `<button type="button" role="option" data-i="${i}" title="${esc(p.name)}"><img src="assets/pets/${p.slug}.png" alt="${esc(p.name)}" width="192" height="208" loading="lazy"></button>`).join('');
  $('gbgs').innerHTML = GBGS.map((b, i) => b.up ? `<button type="button" class="up" data-i="${i}">Your image</button>`
    : `<button type="button" role="option" data-i="${i}" title="${esc(b.label)}" aria-label="${esc(b.label)}" style="${b.thumb ? `background-image:url('${b.thumb}')` : `background:${b.color}`}"></button>`).join('');
  const gsync = () => {
    $('gpets').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === gs.pet)));
    $('gbgs').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === gs.bg)));
    $('gmoves').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.move === gs.move)));
    $('gpetName').textContent = M.pets[gs.pet].name; $('gbgName').textContent = GBGS[gs.bg].label;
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
    gs.pet = Math.floor(Math.random() * M.pets.length); gs.move = ['hop', 'think', 'busy'][Math.floor(Math.random() * 3)];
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
    const oc = document.createElement('canvas'); oc.width = oc.height = W;
    const c = oc.getContext('2d', { willReadFrequently: true });
    const m = MOVES[gs.move], frames = [];
    for (let f = 0; f < m.n; f++) { gpaint(c, f); frames.push(c.getImageData(0, 0, W, W).data); }
    const gb = encodeGif(frames, W, W, Math.round(m.ms / 10));
    save(gb, `weirdcats-${M.pets[gs.pet].slug}-${gs.move}.gif`);
    $('gnote').textContent = `Saved · ${(gb.size / 1048576).toFixed(1)} MB. Post it and tag @weirdcats_nft.`;
    btn.disabled = false; $('gdlText').textContent = 'Download GIF';
  });

  /* ================= PFP maker ================= */
  const PBG = [['#0c0d0f', 'Charcoal'], ['#2f4872', 'Navy'], ['#2d67ad', 'Mid blue'], ['#026340', 'Dark green'], ['#566744', 'Olive'], ['#01bc1d', 'Bright green'], ['#b3fa03', 'Lime'], ['#b3fbe5', 'Mint'], ['#d0b564', 'Tan'], ['#a85044', 'Brick'], ['#ffe900', 'Yellow'], ['#f6f7f5', 'Paper']];
  const RAIN = ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff'];
  const ps = { cat: Math.max(0, M.cats.findIndex((c) => c.n === 9)), bg: 1, ring: 'rainbow', zoom: 94, x: 0, y: 0, round: true };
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
    const cat = M.cats[ps.cat], [cx0, cy0, D0] = cat.crop, z = ps.zoom / 100;
    c.clearRect(0, 0, W, W);
    c.save();
    if (roundOut) { c.beginPath(); c.arc(W / 2, W / 2, W / 2, 0, Math.PI * 2); c.clip(); }
    c.fillStyle = PBG[ps.bg][0]; c.fillRect(0, 0, W, W);
    if (ps.ring === 'glow') { const gr = c.createRadialGradient(W / 2, W * .42, W * .05, W / 2, W * .45, W * .55); gr.addColorStop(0, 'rgba(255,255,255,.28)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, W, W); }
    // crop square (cx0, cy0, D0) of the 1024 art maps to the full canvas at zoom 1
    const s = W / D0 * z, ox = W / 2 - (cx0 + D0 / 2) * s + ps.x * W, oy = W / 2 - (cy0 + D0 / 2) * s + ps.y * W;
    c.imageSmoothingEnabled = false;
    c.drawImage(pcur.cat, Math.round(ox), Math.round(oy), Math.round(1024 * s), Math.round(1024 * s));
    if (ps.ring === 'rainbow' || ps.ring === 'white') c.drawImage(ringCanvas(ps.ring), 0, 0, W, W);
    c.restore();
  };
  const pload = async () => {
    const my = ++ptok, cat = M.cats[ps.cat];
    const ci = await img(`assets/cats/cat-${pad(cat.n)}.png`); if (my !== ptok) return;
    pcur = { cat: ci }; ppaint(pg);
  };
  const nm = (c) => c.name || `#${pad(c.n)}`;
  $('pcats').innerHTML = M.cats.map((c, i) => `<button type="button" role="option" data-i="${i}" title="${esc(nm(c))}"><img src="assets/thumbs/cat-${pad(c.n)}.webp" alt="${esc(nm(c))}" width="320" height="320" loading="lazy"></button>`).join('');
  $('pbgs').innerHTML = PBG.map(([col, l], i) => `<button type="button" role="option" data-i="${i}" title="${l}" aria-label="${l}" style="background:${col}"></button>`).join('');
  const psync = () => {
    $('pcats').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === ps.cat)));
    $('pbgs').querySelectorAll('button').forEach((x) => x.setAttribute('aria-selected', String(+x.dataset.i === ps.bg)));
    $('prings').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.ring === ps.ring)));
    $('pcatName').textContent = nm(M.cats[ps.cat]); $('pbgName').textContent = PBG[ps.bg][1];
    $('pzoom').value = ps.zoom; $('pwrap').classList.toggle('round', ps.round); $('pshape').setAttribute('aria-pressed', String(ps.round));
    pload();
  };
  $('pcats').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { ps.cat = +b.dataset.i; ps.x = ps.y = 0; ps.zoom = 94; psync(); } });
  $('pbgs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { ps.bg = +b.dataset.i; psync(); } });
  $('prings').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { ps.ring = b.dataset.ring; psync(); } });
  $('pzoom').addEventListener('input', (e) => { ps.zoom = +e.target.value; ppaint(pg); });
  $('preset').addEventListener('click', () => { ps.x = ps.y = 0; ps.zoom = 94; psync(); });
  $('pshape').addEventListener('click', () => { ps.round = !ps.round; psync(); });
  dragger($('pdrag'), pcv.parentElement, (s, dx, dy) => { ps.x = Math.max(-.4, Math.min(.4, s.x + dx)); ps.y = Math.max(-.4, Math.min(.4, s.y + dy)); ppaint(pg); }, () => ({ x: ps.x, y: ps.y }));
  const pexport = (round) => {
    const oc = document.createElement('canvas'); oc.width = oc.height = W; ppaint(oc.getContext('2d'), round);
    oc.toBlob((b) => save(b, `weirdcats-pfp-${pad(M.cats[ps.cat].n)}${round ? '-round' : ''}.png`), 'image/png');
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
    tab(location.hash === '#pfp' ? 'pfp' : 'gif');
    (document.fonts && document.fonts.load ? document.fonts.load('700 72px Silkscreen') : Promise.resolve()).then(() => { gsync(); psync(); }, () => { gsync(); psync(); });
  }
  try { const s = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (s && Date.now() - s.t < 6 * 3600e3) unlock(s.addr, s.n); } catch (e) { /* ignore */ }
  if (CFG.demo && CFG.autoOpen) unlock(null, 0);
})();
