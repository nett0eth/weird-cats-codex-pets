// Weird Cats Plush Pets: SHARE. After a run, a card "I PLUSHIFIED <CAT>!" (pixel cat -> plush) as a PNG and an animated GIF,
// plus a ready X post. X's web intent can't attach media, so POST ON X first copies the PNG to the clipboard (paste it with Ctrl+V).
//   plushShare.open({ cat: { key, name, dots, strip }, stats: { weird, fluff, glitch }, url })   (the pixel cat faces the viewer: strip cell 16)
// Assets (relative to this file): share/<dots>.webp = 15 plush frames 384x416 (idle 6, waving 4, jumping 5), share/frames.json,
// ../pixel/<key>.webp = the pixel strip (17 cells of 96x104), plush/plate.webp = the plush world set.
(() => {
  const BASE = document.currentScript.src.replace(/[^/]*$/, '');
  const W = 1200, H = 675;                               // X large-image card, 16:9
  const GIF_W = 720, GIF_H = 405;
  const RB = ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#008cff', '#6844ff', '#ff49cf'];
  const PX = { w: 96, h: 104 }, PLATE = { w: 1280, h: 1024, ped: [640, 665.1, 143.2] }, CAT_OUT = 3.3;
  const load = src => new Promise((ok, no) => { const im = new Image(); im.crossOrigin = 'anonymous'; im.onload = () => ok(im); im.onerror = no; im.src = src; });
  let meta = null, plate = null, logo = null;

  // ---------- drawing ----------
  function stepRect(x, y, w, h, s = 3) {                // a rectangle with 3-step pixel corners, as a path
    const p = new Path2D(), c = s * 3;
    p.moveTo(x + c, y); p.lineTo(x + w - c, y); p.lineTo(x + w - c, y + s); p.lineTo(x + w - 2 * s, y + s); p.lineTo(x + w - 2 * s, y + 2 * s); p.lineTo(x + w - s, y + 2 * s); p.lineTo(x + w - s, y + c); p.lineTo(x + w, y + c);
    p.lineTo(x + w, y + h - c); p.lineTo(x + w - s, y + h - c); p.lineTo(x + w - s, y + h - 2 * s); p.lineTo(x + w - 2 * s, y + h - 2 * s); p.lineTo(x + w - 2 * s, y + h - s); p.lineTo(x + w - c, y + h - s); p.lineTo(x + w - c, y + h);
    p.lineTo(x + c, y + h); p.lineTo(x + c, y + h - s); p.lineTo(x + 2 * s, y + h - s); p.lineTo(x + 2 * s, y + h - 2 * s); p.lineTo(x + s, y + h - 2 * s); p.lineTo(x + s, y + h - c); p.lineTo(x, y + h - c);
    p.lineTo(x, y + c); p.lineTo(x + s, y + c); p.lineTo(x + s, y + 2 * s); p.lineTo(x + 2 * s, y + 2 * s); p.lineTo(x + 2 * s, y + s); p.lineTo(x + c, y + s); p.lineTo(x + c, y); p.closePath();
    return p;
  }
  function rainbow(ctx, x0, x1) { const g = ctx.createLinearGradient(x0, 0, x1, 0); RB.forEach((c, i) => g.addColorStop(i / (RB.length - 1), c)); return g; }
  // the site's frame: a thin rainbow outline with stepped corners around a near-black face
  function frame(ctx, x, y, w, h, face) {
    ctx.save(); ctx.shadowColor = 'rgba(255,59,214,.28)'; ctx.shadowBlur = 18; ctx.fillStyle = rainbow(ctx, x, x + w); ctx.fill(stepRect(x, y, w, h)); ctx.restore();
    ctx.save(); ctx.clip(stepRect(x + 3, y + 3, w - 6, h - 6)); ctx.fillStyle = face; ctx.fillRect(x, y, w, h); ctx.restore();
  }
  function tag(ctx, text, x, y, col, align = 'left') {
    ctx.font = '15px Silkscreen'; ctx.textBaseline = 'middle'; ctx.textAlign = align; ctx.fillStyle = col;
    const w = ctx.measureText(text).width, bx = align === 'left' ? x : x - w - 14;
    ctx.save(); ctx.shadowColor = col; ctx.shadowBlur = 8; ctx.fillRect(bx, y - 4, 8, 8); ctx.restore();
    ctx.fillText(text.toUpperCase(), align === 'left' ? x + 16 : x, y + 1);
  }
  // headline: white pixel letters, a hard dark outline and a stepped rainbow extrusion, one colour per letter
  function headline(ctx, text, cx, y, size) {
    ctx.font = `${size}px Tiny5`; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    const chars = [...text], ws = chars.map(ch => ctx.measureText(ch).width), tw = ws.reduce((a, b) => a + b, 0) + (chars.length - 1) * size * .06;
    let x = cx - tw / 2;
    chars.forEach((ch, i) => {
      if (ch !== ' ') {
        const col = RB[i % RB.length];
        ctx.lineWidth = 6; ctx.lineJoin = 'miter'; ctx.strokeStyle = '#07080a';
        ctx.strokeText(ch, x + 7, y + 7); ctx.fillStyle = col; ctx.fillText(ch, x + 7, y + 7);   // the coloured extrusion, outlined
        ctx.strokeText(ch, x, y);
        ctx.fillStyle = '#ffffff'; ctx.fillText(ch, x, y);
      }
      x += ws[i] + size * .06;
    });
  }
  function bars(ctx, x, y, w, stats) {
    const rows = [['weird', '#ffe600'], ['fluff', '#00e4ff'], ['glitch', '#a6ff2e']];
    rows.forEach(([k, col], r) => {
      const yy = y + r * 26; ctx.font = '16px Tiny5'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.fillStyle = '#9aa0a6'; ctx.fillText(k.toUpperCase(), x, yy);
      const bx = x + 84, cw = (w - 84 - 9 * 4) / 10;
      for (let i = 0; i < 10; i++) { ctx.fillStyle = i < (stats[k] ?? 0) ? col : 'rgba(255,255,255,.08)'; ctx.fillRect(bx + i * (cw + 4), yy - 5, cw, 10); }
    });
  }
  // three stepped arrows marching right (pixel world -> plush world), filled with the frames' rainbow, with an RGB-split glitch
  function chevron(ctx, x, cy, s) {
    for (let k = 0; k < 4; k++) { ctx.fillRect(x + k * s, cy - (4 - k) * s, s, s); ctx.fillRect(x + k * s, cy + (3 - k) * s, s, s); }
    ctx.fillRect(x + 4 * s, cy - s, s, s); ctx.fillRect(x + 4 * s, cy, s, s);
  }
  function chevrons(ctx, cx, cy, t) {
    t = Math.max(0, t); const s = 9, x0 = cx - 64, step = Math.floor(t * 8), hash = n => ((Math.sin(n * 91.7) * 43758.5) % 1 + 1) % 1;
    const glitch = hash(step) < .3, jx = glitch ? Math.round((hash(step + .5) - .5) * 10) : 0;
    for (let i = 0; i < 3; i++) {
      const x = x0 + i * 44 + jx, lit = (Math.floor(t * 6) % 3) === i;
      if (glitch) {                                       // RGB split: cyan left, red right, under the rainbow
        ctx.globalAlpha = .7; ctx.fillStyle = '#00e4ff'; chevron(ctx, x - 3, cy, s); ctx.fillStyle = '#ff4940'; chevron(ctx, x + 3, cy, s);
      }
      ctx.globalAlpha = lit ? 1 : .45;
      const g = ctx.createLinearGradient(x, cy - 4 * s, x + 5 * s, cy + 4 * s), off = (t * .6 + i * .33) % 1;
      RB.forEach((c, k) => g.addColorStop(((k / RB.length) + off) % 1, c));
      ctx.fillStyle = g; chevron(ctx, x, cy, s);
      if (lit) { ctx.save(); ctx.shadowColor = RB[(i * 3 + step) % RB.length]; ctx.shadowBlur = 16; chevron(ctx, x, cy, s); ctx.restore(); }
    }
    ctx.globalAlpha = 1;
  }
  // "Turn your Weird Cat into a plush pet for Codex and your ChatGPT Dot": plush pet lime, Codex neon cyan, ChatGPT Dot a flowing rainbow (as on the page)
  function purpose(ctx, cx, y, size, t) {
    const parts = [['Turn your Weird Cat into a ', '#e6e8ea'], ['plush pet', '#a6ff2e'], [' for ', '#e6e8ea'], ['Codex', 'cyan'], [' and your ', '#e6e8ea'], ['ChatGPT Dot', 'rainbow']];
    ctx.font = `${size}px VT323`; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    const ws = parts.map(([p]) => ctx.measureText(p).width); let x = cx - ws.reduce((a, b) => a + b, 0) / 2;
    parts.forEach(([p, col], i) => {
      ctx.save();
      if (col === 'cyan') { ctx.fillStyle = '#00eadb'; ctx.shadowColor = 'rgba(0,234,219,.8)'; ctx.shadowBlur = 12; }
      else if (col === 'rainbow') { const g = ctx.createLinearGradient(x, 0, x + ws[i], 0), off = ((t || 0) * .25) % 1; RB.forEach((c, k) => g.addColorStop(((k / RB.length) + off) % 1, c)); ctx.fillStyle = g; ctx.shadowColor = 'rgba(255,73,207,.45)'; ctx.shadowBlur = 10; }
      else ctx.fillStyle = col;
      ctx.fillText(p, x, y); ctx.restore(); x += ws[i];
    });
  }
  // one card frame; `f` = plush frame index into the strip, `t` = seconds (chevrons)
  function draw(ctx, S, f, t, dir = S.look) {
    ctx.imageSmoothingEnabled = true; ctx.fillStyle = '#0c0d0f'; ctx.fillRect(0, 0, W, H);
    const vg = ctx.createRadialGradient(W * .5, H * .45, 60, W * .5, H * .5, W * .7); vg.addColorStop(0, 'rgba(0,190,200,.08)'); vg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    const head = (S.headline || `I plushified ${S.cat.name}!`).toUpperCase(); ctx.font = '70px Tiny5';
    const hs = Math.min(70, 70 * 1080 / (ctx.measureText(head).width * 1.06));
    headline(ctx, head, W / 2, 80, hs);

    // pixel world
    const L = { x: 44, y: 106, w: 448, h: 404 };
    const pf = ctx.createLinearGradient(0, L.y, 0, L.y + L.h); pf.addColorStop(0, '#0f1c21'); pf.addColorStop(1, '#0a0c0f'); frame(ctx, L.x, L.y, L.w, L.h, pf);
    tag(ctx, 'pixel world', L.x + 24, L.y + 30, '#00eadb');
    const k = 2.85, pw = PX.w * k, ph = PX.h * k, px = L.x + (L.w - pw) / 2, py = L.y + 42;
    ctx.save(); ctx.globalAlpha = .5; ctx.fillStyle = '#000'; ctx.beginPath(); ctx.ellipse(L.x + L.w / 2, py + ph - 10, pw * .32, 9, 0, 0, 6.283); ctx.fill(); ctx.restore();
    ctx.imageSmoothingEnabled = false; ctx.drawImage(S.pixel, dir * PX.w, 0, PX.w, PX.h, px, py, pw, ph); ctx.imageSmoothingEnabled = true;
    bars(ctx, L.x + 28, L.y + L.h - 62, L.w - 56, S.stats);

    chevrons(ctx, W / 2 + 4, L.y + L.h / 2, t);

    // plush world: the rendered set, the plush on its pedestal
    const R = { x: W - 44 - 448, y: 106, w: 448, h: 404 };
    frame(ctx, R.x, R.y, R.w, R.h, '#111316');
    ctx.save(); ctx.clip(stepRect(R.x + 3, R.y + 3, R.w - 6, R.h - 6));
    const [pedX, pedY, u] = PLATE.ped, catW = 300, kp = catW / (CAT_OUT * u);   // plush width in card px
    const cx = R.x + R.w / 2, pedTop = R.y + R.h * .8;
    ctx.drawImage(plate, cx - pedX * kp, pedTop - pedY * kp, PLATE.w * kp, PLATE.h * kp);
    const cs = catW / meta.w * 1.12, cwid = meta.w * cs, chgt = meta.h * cs;
    ctx.drawImage(S.plush, f * meta.w, 0, meta.w, meta.h, cx - cwid / 2, pedTop - chgt * .9, cwid, chgt);
    ctx.restore();
    tag(ctx, 'plush world', R.x + R.w - 24, R.y + 30, '#ffe600', 'right');

    // footer, centred and bigger: the felt logo + PLUSH PETS, the purpose line (Codex / ChatGPT Dot / plush pet in the site's colours), the site
    const ly = 560, lh = 48, lw = logo.width / logo.height * lh;
    ctx.font = '37px Tiny5'; const tw = ctx.measureText('PLUSH PETS').width, gap = 18, lx = (W - (lw + gap + tw)) / 2;
    ctx.drawImage(logo, lx, ly - lh / 2, lw, lh);
    ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.fillStyle = '#fff'; ctx.fillText('PLUSH PETS', lx + lw + gap, ly + 1);
    purpose(ctx, W / 2, ly + 48, 37, t);
    ctx.save(); ctx.font = '23px Silkscreen'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#a6ff2e'; ctx.shadowColor = 'rgba(166,255,46,.6)'; ctx.shadowBlur = 12;
    ctx.fillText('WEIRDCATS.XYZ', W / 2, ly + 90); ctx.restore();
  }

  // ---------- frames, PNG, GIF ----------
  function timeline() {                                   // idle, wave twice, idle, jump: [frame index, ms]
    const R = meta.rows, seq = [], at = { idle: 0, waving: R.idle.length, jumping: R.idle.length + R.waving.length };
    const run = name => R[name].forEach((ms, i) => seq.push([at[name] + i, ms]));
    run('idle'); run('waving'); run('waving'); run('idle'); run('jumping');
    return seq;
  }
  // The pixel cat turns its head while the plush plays: strip cells 0-15 look around (0 = up, clockwise), 16 faces the viewer.
  // Never towards the back: every cat sweeps right (4), down (8), left (12), comes back through down and ends facing the viewer.
  function lookTrack(slug, total) {
    const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
    const turn = [...range(4, 12), ...range(8, 11).reverse()];
    const tr = [[16, 1100], ...turn.map(d => [d, 105]), [16, 0]];
    tr[tr.length - 1][1] = Math.max(300, total - tr.reduce((a, [, ms]) => a + ms, 0));
    return tr;
  }
  function loop(S) {                                      // the plush timeline and the look track merged: [plush frame, look dir, ms]
    const a = timeline(), total = a.reduce((n, [, ms]) => n + ms, 0), b = lookTrack(S.slug, total), out = [];
    let i = 0, j = 0, ra = a[0][1], rb = b[0][1];
    while (i < a.length && j < b.length) {
      const ms = Math.min(ra, rb); if (ms > 0) out.push([a[i][0], b[j][0], ms]);
      ra -= ms; rb -= ms;
      if (ra <= 0) { i++; ra = a[i]?.[1] ?? 0; } if (rb <= 0) { j++; rb = b[j]?.[1] ?? 0; }
    }
    return out;
  }
  const canvasOf = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
  function png(S) {
    const c = canvasOf(W, H); draw(c.getContext('2d'), S, 0, 0);
    return new Promise(ok => c.toBlob(ok, 'image/png'));
  }
  async function gif(S, onProgress) {
    const { GIFEncoder, quantize, applyPalette } = await import('https://cdn.jsdelivr.net/npm/gifenc@1.0.3/dist/gifenc.esm.js');
    const big = canvasOf(W, H), bx = big.getContext('2d'), small = canvasOf(GIF_W, GIF_H), sx = small.getContext('2d', { willReadFrequently: true });
    const seq = loop(S), frames = []; let t = 0;
    for (const [f, dir, ms] of seq) {
      draw(bx, S, f, t, dir); sx.drawImage(big, 0, 0, GIF_W, GIF_H);
      frames.push([sx.getImageData(0, 0, GIF_W, GIF_H).data, ms]); t += ms / 1000;
    }
    // one palette for the whole loop, from a few frames spread over it (the set is static, only the plush and the arrows move)
    const pick = [0, .3, .55, .8].map(q => frames[Math.floor(q * (frames.length - 1))][0]), sample = new Uint8ClampedArray(pick.reduce((n, a) => n + a.length, 0));
    let o = 0; for (const a of pick) { sample.set(a, o); o += a.length; }
    const palette = quantize(sample, 256), enc = GIFEncoder();
    for (let i = 0; i < frames.length; i++) {
      const [data, ms] = frames[i];
      enc.writeFrame(applyPalette(data, palette), GIF_W, GIF_H, { palette: i ? undefined : palette, delay: ms, repeat: 0 });
      onProgress?.((i + 1) / frames.length); if (i % 4 === 3) await new Promise(r => setTimeout(r));
    }
    enc.finish(); return new Blob([enc.bytes()], { type: 'image/gif' });
  }
  function save(blob, name) {
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: name });
    document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  // ---------- the dialog ----------
  const CSS = `
  .psh { padding:0; border:0; background:transparent; max-width:min(860px, calc(100vw - 32px)); width:100%; color:#f6f7f5; }
  .psh::backdrop { background:rgba(5,6,8,.78); }
  .psh-ring { padding:3px; background:linear-gradient(100deg,#ff453a,#ff9f0a 16%,#ffe900 30%,#64ff00 43%,#00eadb 58%,#008cff 72%,#6844ff 85%,#ff49cf); clip-path:var(--step6); filter:drop-shadow(0 0 14px rgba(255,59,214,.3)); }
  .psh-core { padding:18px 20px 20px; background:#0c0d0f; clip-path:var(--step6); box-shadow:inset 2px 2px 0 rgba(255,255,255,.12), inset -2px -2px 0 rgba(0,0,0,.6); }
  .psh-bar { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:12px; }
  .psh-bar h2 { margin:0; font:26px/1 Tiny5, monospace; letter-spacing:.06em; text-transform:uppercase; }
  .psh-x { width:36px; height:36px; font:16px/1 Silkscreen, monospace; color:#fff; background:#1a1d21; border:0; cursor:pointer; clip-path:var(--step6); }
  .psh-x:is(:hover, :focus-visible) { color:#000; background:#fff; outline:none; }
  .psh canvas { display:block; width:100%; height:auto; image-rendering:auto; background:#0c0d0f; }
  .psh-acts { display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; }
  .psh-b { padding:2px; border:0; cursor:pointer; background:linear-gradient(100deg,#ff453a,#ff9f0a 16%,#ffe900 30%,#64ff00 43%,#00eadb 58%,#008cff 72%,#6844ff 85%,#ff49cf); clip-path:var(--step6); transition:transform 120ms steps(2); }
  .psh-b > span { display:block; padding:10px 16px 9px; font:15px/1 Silkscreen, monospace; letter-spacing:.06em; text-transform:uppercase; color:#f6f7f5; background:#0c0d0f; clip-path:var(--step6); box-shadow:inset 2px 2px 0 rgba(255,255,255,.14), inset -2px -2px 0 rgba(0,0,0,.6); white-space:nowrap; }
  .psh-b.main { padding:3px; animation:psh-glow 2.4s steps(8, end) infinite alternate; }
  .psh-b.main > span { color:#fff; text-shadow:-1px 0 0 #00e4ff, 1px 0 0 #ff4940; }
  @keyframes psh-glow { from { filter:drop-shadow(0 0 4px rgba(0,234,219,.35)); } to { filter:drop-shadow(0 0 14px rgba(255,73,207,.45)); } }
  .psh-b:is(:hover, :focus-visible) { transform:translateY(-2px); outline:none; filter:drop-shadow(0 0 12px rgba(59,216,255,.6)); }
  .psh-b:disabled { cursor:progress; opacity:.6; transform:none; }
  .psh-post { display:flex; align-items:flex-start; gap:10px; margin-top:12px; }
  .psh-copy { flex:1; margin:0; padding:10px 12px; white-space:pre-wrap; font:18px/1.2 VT323, monospace; color:#c8ccd0; background:#08090b; box-shadow:inset 0 0 0 2px #23262b; }
  .psh-hint { min-height:1.2em; margin:12px 0 0; font:19px/1.2 VT323, monospace; color:#a6ff2e; }
  @media (prefers-reduced-motion: reduce) { .psh-b { transition:none; } .psh-b.main { animation:none; } }`;
  let dlg, cv, ctx, raf = 0, S = null, pngBlob = null, gifBlob = null;
  function ui() {
    if (dlg) return;
    document.head.append(Object.assign(document.createElement('style'), { textContent: CSS }));
    dlg = document.createElement('dialog'); dlg.className = 'psh'; dlg.setAttribute('aria-labelledby', 'pshTitle');
    dlg.innerHTML = `<div class="psh-ring"><div class="psh-core">
      <div class="psh-bar"><h2 id="pshTitle">Share your plush</h2><button class="psh-x" type="button" aria-label="Close">X</button></div>
      <canvas width="${W}" height="${H}" role="img" aria-label="Share card preview"></canvas>
      <div class="psh-acts">
        <button class="psh-b main" type="button" data-act="x"><span>Post on X &#9656;</span></button>
        <button class="psh-b" type="button" data-act="gif"><span>Save GIF</span></button>
        <button class="psh-b" type="button" data-act="png"><span>Save image</span></button>
      </div>
      <div class="psh-post"><p class="psh-copy" aria-label="Post text"></p><button class="psh-b" type="button" data-act="shuffle" aria-label="Another text" title="Another text"><span>&#8635;</span></button></div>
      <p class="psh-hint" role="status" aria-live="polite"></p></div></div>`;
    document.body.append(dlg);
    cv = dlg.querySelector('canvas'); ctx = cv.getContext('2d');
    dlg.querySelector('.psh-x').onclick = () => dlg.close();
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', () => { cancelAnimationFrame(raf); raf = 0; window.dispatchEvent(new Event('plushshare:close')); });
    dlg.querySelector('[data-act="x"]').onclick = postX;
    dlg.querySelector('[data-act="png"]').onclick = async () => { save(pngBlob ?? await png(S), `plushified-${S.slug}.png`); hint('Image saved.'); };
    dlg.querySelector('[data-act="gif"]').onclick = saveGif;
    dlg.querySelector('[data-act="shuffle"]').onclick = () => { copyAt++; showCopy(); };
  }
  const hint = t => { dlg.querySelector('.psh-hint').textContent = t; };
  const hintLink = (t, label, href) => { const h = dlg.querySelector('.psh-hint'); h.textContent = t;
    h.append(Object.assign(document.createElement('a'), { textContent: label, href, target: '_blank', rel: 'noopener noreferrer', style: 'color:#00eadb' })); };
  function animate() {                                    // the live preview plays the same loop as the GIF
    const seq = loop(S), total = seq.reduce((a, [, , ms]) => a + ms, 0), t0 = performance.now();
    const tick = now => {
      let el = Math.max(0, now - t0) % total, f = seq[0][0], dir = seq[0][1]; for (const [i, d, ms] of seq) { if (el < ms) { f = i; dir = d; break; } el -= ms; }
      draw(ctx, S, f, Math.max(0, now - t0) / 1000, dir); raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
  }
  // the post, in the owner's format: a headline with 🧸, the body, a blank line, the call with 👇, the link on its own line.
  // A few voices, picked per cat (so not everyone posts the same line); ↻ deals the next one.
  const COPY = [
    n => `I plushified ${n} 🧸\nMy pixel @weirdcats_nft is now a plush pet for Codex\nand my ChatGPT Dot.\n\nPick yours and run the machine 👇`,
    n => `${n} went in as pixels and came out as felt 🧸\nMy @weirdcats_nft now lives in Codex\nand in my ChatGPT Dot.\n\nYour turn 👇`,
    n => `Plushified ${n} 🧸\nMy @weirdcats_nft is my new Codex pet\nand the look of my ChatGPT Dot.\n\nChoose your fighter 👇`,
    n => `${n} is a plush now 🧸\nMy pixel @weirdcats_nft floats, blinks\nand watches me code in Codex.\n\nPlushify yours 👇`,
    n => `Pixel in, plush out 🧸\n${n} from @weirdcats_nft now hangs out in Codex\nand in my ChatGPT Dot.\n\nRun the machine 👇`,
    n => `${n} survived the Plushifier 🧸\nMy @weirdcats_nft in felt, ready for Codex\nand my ChatGPT Dot.\n\nPick your cat 👇`,
  ];
  const seedOf = t => [...t].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), 2166136261) >>> 0;
  let copyAt = 0;
  const postText = () => `${COPY[copyAt % COPY.length](S.cat.name)}\n${S.url}`;
  const showCopy = () => { dlg.querySelector('.psh-copy').textContent = postText(); };
  async function postX() {
    const blob = pngBlob ?? await png(S), u = `https://x.com/intent/post?text=${encodeURIComponent(postText())}`;   // the link is the post's last line
    // phones: the system share sheet hands the image and the text to the X app in one go
    if (matchMedia('(hover: none)').matches && navigator.canShare) {
      const file = new File([blob], `plushified-${S.slug}.png`, { type: 'image/png' });
      if (navigator.canShare({ files: [file] })) {
        try { await navigator.share({ files: [file], text: postText() }); hint('Shared!'); return; }
        catch (e) { if (e?.name === 'AbortError') return; }   // cancelled: stay here; anything else falls back to the intent
      }
    }
    let copied = false;
    try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]); copied = true; } catch {}
    const win = window.open(u, '_blank', 'noopener,noreferrer');
    const touch = matchMedia('(hover: none)').matches;
    const msg = copied && !touch ? 'Card copied. Paste it into your post (Ctrl+V or Cmd+V).' : 'Save the image or the GIF, then add it to your post.';
    if (win === null && !copied) hintLink(msg + ' ', 'Open X', u);   // some browsers block the window when it opens after the copy
    else hint(msg);
  }

  async function saveGif() {
    const b = dlg.querySelector('[data-act="gif"]'); b.disabled = true;
    try {
      gifBlob ??= await gif(S, p => hint(`Making the GIF... ${Math.round(p * 100)}%`));
      save(gifBlob, `plushified-${S.slug}.gif`); hint(`GIF saved (${(gifBlob.size / 1048576).toFixed(1)} MB). Drop it into your post.`);
    } catch (e) { hint('Could not make the GIF here. Save the image instead.'); console.error(e); }
    b.disabled = false;
  }

  async function open({ cat, stats = {}, look = 16, url = location.href, headline = '' }) {
    ui();
    const slug = cat.name.toLowerCase().replace(/\s+/g, '-');
    try { [meta, plate, logo] = await Promise.all([meta ?? fetch(BASE + 'share/frames.json').then(r => r.json()), plate ?? load(BASE + 'plush/plate.webp'), logo ?? load(BASE + '../brand/weird-cats-felt-w400.webp')]); }
    catch { if (!dlg.open) dlg.showModal(); hint('Could not load the card. Check your connection and try again.'); return; }
    let pixel, plush;
    try { [pixel, plush] = await Promise.all([load(BASE + '../' + cat.strip), load(BASE + `share/${cat.dots}.webp`)]); }
    catch { if (!dlg.open) dlg.showModal(); hint('Could not load the card. Check your connection and try again.'); return; }
    await Promise.all(['62px Tiny5', '15px Silkscreen', '25px VT323'].map(f => document.fonts.load(f).catch(() => {})));
    S = { cat, slug, stats, look, url, pixel, plush, headline }; pngBlob = gifBlob = null; hint('');
    copyAt = seedOf(cat.name) % COPY.length; showCopy();
    if (!dlg.open) dlg.showModal();
    cancelAnimationFrame(raf); animate();
    png(S).then(b => { if (S && S.slug === slug) pngBlob = b; });
    window.dispatchEvent(new Event('plushshare:open'));
  }
  window.plushShare = { open, png: () => png(S), gif: () => gif(S), draw: (c, f = 0) => draw(c.getContext('2d'), S, f, 0) };
})();
