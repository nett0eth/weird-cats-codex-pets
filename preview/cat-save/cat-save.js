/* FIND YOUR CAT, SAVE IT (12/30): no wallet needed. Adds "Save image", "Save GIF" and "Copy link" under the cat
   that the home's Find your cat block shows, and opens ?cat=N links straight on that cat.
   Only minted cats ever reach this point: /reveal/ 404s the rest (gate.php), so nothing new is exposed. */
(() => {
  const root = document.getElementById('rv'); if (!root) return;
  const ART = root.dataset.art || '/reveal/';
  const form = root.querySelector('.rv-form'), inp = root.querySelector('.rv-inp'), links = root.querySelector('.rv-links');
  if (!form || !inp || !links) return;
  const SCALE = 4; // strip frames are 200 px, the token PNG is 800 px: same pixels, 4x
  // head-turn loop for the GIF: [strip frame, ms]. Frame 0 looks at you, 1-8 = up, up-right, right ... up-left
  const LOOP = [[0, 900], [3, 420], [2, 260], [1, 300], [8, 260], [7, 420], [6, 260], [5, 300], [4, 260], [3, 360], [0, 700]];
  const mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && /Mac/.test(navigator.platform));
  const walletBrowser = mobile && !!(window.ethereum || /MetaMask|Rabby|Trust|CoinbaseWallet|Phantom|OKApp|Rainbow|Zerion/i.test(navigator.userAgent));
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; };


  // styles live here so the live index only needs one <script> line
  const st = el('style'); st.textContent = `
.cs-bar{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 4px}.cs-bar[hidden]{display:none}.cs-bar .rv-btn{cursor:pointer;font:inherit}
.cs-bar .rv-btn[disabled]{opacity:.6;cursor:wait}.cs-msg{min-height:1.2em;margin:6px 0 0;font-size:.9rem;opacity:.8;word-break:break-all}
.cs-sheet{position:fixed;inset:0;z-index:9999;background:rgba(6,7,9,.92);display:flex;align-items:center;justify-content:center;padding:18px}
.cs-card{max-width:min(92vw,520px);text-align:center;color:#fff;font-family:'Space Grotesk',system-ui,sans-serif}
.cs-card img{width:100%;height:auto;image-rendering:pixelated;border-radius:10px;-webkit-touch-callout:default;user-select:auto}
.cs-hint{margin:12px 0;font-size:1rem}`; document.head.append(st);
  const lede = root.querySelector('#rv-find .rv-lede');
  if (lede) lede.textContent = 'Type a token number to meet it, then save it as an image or a GIF. No wallet needed.';

  /* ---------- tiny GIF encoder (exact palette, the cats use under 64 colours) ---------- */
  function gif(frames, w, h, delays) { // frames: Uint8ClampedArray RGBA, all w x h
    const pal = new Map(), cols = [], idx = [];
    for (const f of frames) { const ix = new Uint8Array(w * h);
      for (let i = 0, p = 0; i < ix.length; i++, p += 4) { const k = (f[p] << 16) | (f[p + 1] << 8) | f[p + 2];
        let c = pal.get(k); if (c === undefined) { if (cols.length < 256) { c = cols.length; pal.set(k, c); cols.push(k); } else c = near(k); } ix[i] = c; }
      idx.push(ix); }
    function near(k) { let b = 0, bd = 1e9; const r = k >> 16, g = (k >> 8) & 255, bl = k & 255;
      cols.forEach((q, i) => { const d = (r - (q >> 16)) ** 2 + (g - ((q >> 8) & 255)) ** 2 + (bl - (q & 255)) ** 2; if (d < bd) { bd = d; b = i; } }); return b; }
    let bits = 1; while ((1 << bits) < cols.length) bits++; bits = Math.max(2, bits);
    const out = []; const b = v => out.push(v & 255), w16 = v => { b(v); b(v >> 8); }, str = s => { for (const ch of s) b(ch.charCodeAt(0)); };
    str('GIF89a'); w16(w); w16(h); b(0xf0 | (bits - 1)); b(0); b(0);
    for (let i = 0; i < 1 << bits; i++) { const q = cols[i] || 0; b(q >> 16); b(q >> 8); b(q); }
    str('\x21\xff\x0bNETSCAPE2.0'); b(3); b(1); w16(0); b(0); // loop forever
    idx.forEach((ix, n) => {
      b(0x21); b(0xf9); b(4); b(0); w16(Math.round(delays[n] / 10)); b(0); b(0);
      b(0x2c); w16(0); w16(0); w16(w); w16(h); b(0);
      lzw(ix, bits);
    });
    b(0x3b); return new Uint8Array(out);
    function lzw(ix, min) {
      b(min); const clear = 1 << min, eoi = clear + 1; let size = min + 1, next = eoi + 1, dict = new Map();
      let acc = 0, nb = 0; const blk = [];
      const put = c => { acc |= c << nb; nb += size; while (nb >= 8) { blk.push(acc & 255); acc >>>= 8; nb -= 8; } };
      put(clear); let pre = ix[0];
      for (let i = 1; i < ix.length; i++) { const k = ix[i], key = pre * 4096 + k, hit = dict.get(key);
        if (hit !== undefined) { pre = hit; continue; }
        put(pre);
        if (next < 4096) { dict.set(key, next++); if (next > (1 << size) && size < 12) size++; }
        else { put(clear); dict = new Map(); size = min + 1; next = eoi + 1; }
        pre = k; }
      put(pre); put(eoi); if (nb > 0) blk.push(acc & 255);
      for (let i = 0; i < blk.length; i += 255) { const s = blk.slice(i, i + 255); b(s.length); s.forEach(b); }
      b(0);
    }
  }

  /* ---------- token data ---------- */
  const cache = {};
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
  async function token(n) {
    if (cache[n]) return cache[n];
    const h = await fetch(ART + 'html/' + n + '.html').then(r => { if (!r.ok) throw 0; return r.text(); });
    const s = h.match(/data-strip="(data:image\/png;base64,[A-Za-z0-9+/=]+)"/); if (!s) throw 0;
    const [strip, png] = await Promise.all([load(s[1]), fetch(ART + 'images/' + n + '.png').then(r => { if (!r.ok) throw 0; return r.blob(); })]);
    const pi = await load(URL.createObjectURL(png)), c = document.createElement('canvas'); c.width = c.height = 1;
    const x = c.getContext('2d'); x.drawImage(pi, 5, 5, 1, 1, 0, 0, 1, 1); const d = x.getImageData(0, 0, 1, 1).data;
    // the CDN may hand phones a WebP for images/N.png: redraw it so the saved file is always a real PNG
    const o = document.createElement('canvas'); o.width = pi.naturalWidth; o.height = pi.naturalHeight; o.getContext('2d').drawImage(pi, 0, 0);
    const out = await new Promise(ok => o.toBlob(ok, 'image/png'));
    return (cache[n] = { strip, png: out || png, bg: `rgb(${d[0]},${d[1]},${d[2]})` });
  }
  async function makeGif(n) {
    const t = await token(n), fs = t.strip.height, S = fs * SCALE, c = document.createElement('canvas'); c.width = c.height = S;
    const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = false;
    const frames = [], delays = [];
    for (const [f, ms] of LOOP) { x.fillStyle = t.bg; x.fillRect(0, 0, S, S); x.drawImage(t.strip, f * fs, 0, fs, fs, 0, 0, S, S);
      frames.push(x.getImageData(0, 0, S, S).data); delays.push(ms); }
    return new Blob([gif(frames, S, S, delays)], { type: 'image/gif' });
  }

  /* ---------- saving: share sheet on phones (Save Image / Save to Photos), download on computers ---------- */
  async function save(blob, name, note) {
    if (window.CS_PREVIEW) return sheet(blob, note); // claude.ai preview frame blocks downloads and sharing
    const file = new File([blob], name, { type: blob.type });
    if (mobile && navigator.canShare && navigator.canShare({ files: [file] })) {
      try { await navigator.share({ files: [file] }); return; } catch (e) { if (e && e.name === 'AbortError') return; }
    }
    if (!mobile) { const a = el('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000); return; }
    sheet(blob, note);
  }
  // last resort on phones: show the file big, press and hold to save
  function sheet(blob, note) {
    const box = el('div', 'cs-sheet'), card = el('div', 'cs-card'), img = el('img'), p = el('p', 'cs-hint', 'Press and hold the ' + note + ' to save it.'), x = el('button', 'rv-btn', 'Close');
    img.src = URL.createObjectURL(blob); img.alt = note;
    card.append(img, p); if (walletBrowser) card.append(el('p', 'cs-hint', "Wallet browsers often block saving. Copy the link and open it in Safari or Chrome."));
    card.append(x); box.append(card); root.append(box);
    const close = () => { URL.revokeObjectURL(img.src); box.remove(); };
    x.addEventListener('click', close); box.addEventListener('click', e => { if (e.target === box) close(); });
  }

  /* ---------- buttons under the cat ---------- */
  let cur = 0;
  const bar = el('div', 'cs-bar'), bImg = el('button', 'rv-btn', 'Save image'), bGif = el('button', 'rv-btn rv-main', 'Save GIF'), bLink = el('button', 'rv-btn', 'Copy link');
  const msg = el('p', 'cs-msg'); msg.setAttribute('aria-live', 'polite');
  const bMk = el('a', 'rv-btn', 'Open in Makers'); bMk.href = './make/';
  bar.append(bGif, bImg, bLink, bMk);
  const busy = (btn, on, txt) => { btn.disabled = on; btn.textContent = txt; };
  bImg.addEventListener('click', async () => { const n = cur; busy(bImg, true, 'Saving...');
    try { const t = await token(n); await save(t.png, 'weird-cat-' + n + '.png', 'image'); msg.textContent = ''; }
    catch (e) { msg.textContent = "Couldn't get #" + n + '. Try again.'; }
    busy(bImg, false, 'Save image'); });
  bGif.addEventListener('click', async () => { const n = cur; busy(bGif, true, 'Making GIF...');
    try { const g = await makeGif(n); await save(g, 'weird-cat-' + n + '.gif', 'GIF'); msg.textContent = ''; }
    catch (e) { msg.textContent = "Couldn't make the GIF for #" + n + '. Try again.'; }
    busy(bGif, false, 'Save GIF'); });
  bLink.addEventListener('click', async () => {
    const url = location.origin + location.pathname + '?cat=' + cur + '#rv-find';
    try { await navigator.clipboard.writeText(url); msg.textContent = 'Link copied. Open it anywhere, no wallet needed.'; }
    catch (e) { msg.textContent = url; }
  });

  // the home's Find your cat writes a "Full screen" link for the cat it shows: that tells us which cat is on screen
  const sync = () => {
    const a = links.querySelector('a[href*="html/"]'), m = a && a.getAttribute('href').match(/html\/(\d+)\.html/);
    if (!m) return;
    const n = +m[1]; if (n !== cur) { cur = n; msg.textContent = ''; }
    bMk.href = './make/?cat=' + n;
    if (bar.parentNode !== links.parentNode || bar.previousSibling !== links) links.after(bar, msg);
    bar.hidden = false;
  };
  new MutationObserver(sync).observe(links, { childList: true, subtree: true }); sync();
  form.addEventListener('submit', () => { bar.hidden = true; msg.textContent = ''; }, true);

  // ?cat=N (or #cat=N) opens that cat straight away
  const q = (location.search.match(/[?&]cat=(\d+)/) || location.hash.match(/cat=(\d+)/) || [])[1];
  if (q) { inp.value = q; setTimeout(() => { form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true }));
    const f = document.getElementById('rv-find'); if (f) f.scrollIntoView(); }, 0); }
})();
