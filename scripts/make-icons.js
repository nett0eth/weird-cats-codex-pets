// Renders the app and tray icons from the art itself (needs Playwright: npx playwright or a global install).
// node scripts/make-icons.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const root = path.join(__dirname, '..');
  const rig = fs.readFileSync(path.join(root, 'src/art/rig.js'), 'utf8');
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.setContent('<canvas id=c></canvas>');
  await pg.addScriptTag({ content: rig });
  const out = await pg.evaluate(() => {
    const R = window.WCRig, rr = R.renderer();
    const p = R.sample('idle', 0.4); p.fx = p.fx || {};
    const { canvas } = rr.draw(p, 'beanie', 0);
    // crop to the cat's pixels
    const g = canvas.getContext('2d'), d = g.getImageData(0, 0, R.PW, R.PH).data;
    let x0 = R.PW, y0 = R.PH, x1 = 0, y1 = 0;
    for (let y = 0; y < R.PH; y++) for (let x = 0; x < R.PW; x++) if (d[(y * R.PW + x) * 4 + 3] > 0) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    // ignore the tail: take the width from the head rows only
    { let a = R.PW, z = 0; const yl = y0 + Math.round((y1 - y0) * 0.55); for (let y = y0; y <= yl; y++) for (let x = 0; x < R.PW; x++) if (d[(y * R.PW + x) * 4 + 3] > 0) { a = Math.min(a, x); z = Math.max(z, x); } x0 = a - 1; x1 = z + 1; }
    const w = x1 - x0 + 1, h = y1 - y0 + 1;
    function icon(size, bg, pad, mono) {
      const c = document.createElement('canvas'); c.width = c.height = size; const q = c.getContext('2d'); q.imageSmoothingEnabled = false;
      if (bg) { q.fillStyle = bg; const r = size * 0.2; q.beginPath(); q.roundRect(size * 0.04, size * 0.04, size * 0.92, size * 0.92, r); q.fill(); }
      const k = Math.floor((size * (1 - pad * 2)) / Math.max(w, h)) || (size * (1 - pad * 2)) / Math.max(w, h);
      const dw = w * k, dh = h * k;
      let src = canvas;
      if (mono) { const m = document.createElement('canvas'); m.width = R.PW; m.height = R.PH; const mg = m.getContext('2d'); mg.drawImage(canvas, 0, 0); mg.globalCompositeOperation = 'source-in'; mg.fillStyle = mono; mg.fillRect(0, 0, R.PW, R.PH); src = m; }
      q.drawImage(src, x0, y0, w, h, Math.round((size - dw) / 2), Math.round((size - dh) / 2 + (bg ? size * 0.03 : 0)), dw, dh);
      return c.toDataURL('image/png').split(',')[1];
    }
    return {
      app: icon(1024, '#e9e6df', 0.14), tray: icon(32, null, 0.0), tray16: icon(16, null, 0.0),
      tmpl: icon(16, null, 0.0, '#000'), tmpl2: icon(32, null, 0.0, '#000'),
    };
  });
  const w = (f, s) => fs.writeFileSync(path.join(root, f), Buffer.from(s, 'base64'));
  w('build/icon.png', out.app); w('src/icons/tray.png', out.tray); w('src/icons/tray@2x.png', out.tray);
  w('src/icons/trayTemplate.png', out.tmpl); w('src/icons/trayTemplate@2x.png', out.tmpl2);
  await b.close(); console.log('icons written');
})();
