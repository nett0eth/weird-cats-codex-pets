const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 720, height: 720 }, deviceScaleFactor: 1.5 });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.clock.install({ time: 0 });
  await p.goto('http://localhost:8766/index.html#play'); await p.evaluate(() => { localStorage.clear(); });
  await p.reload(); await p.addStyleTag({ content: 'h1{visibility:hidden;min-width:196px}' }); await p.clock.runFor(800); await p.evaluate(() => document.fonts.ready);
  const FPS = 30, DT = 1000 / FPS; let f = 0, mx = 360, my = 400; const Z = 2 / 3; const ev = [], cap = [];
  const T = () => f / FPS;
  async function shot() { await p.clock.runFor(DT); await p.screenshot({ path: `/tmp/vid/fr/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 90 }); f++; }
  async function wait(s) { const n = Math.round(s * FPS); for (let i = 0; i < n; i++) await shot(); }
  async function glide(x, y, s, ease = true, raw = false) { if (!raw) { x *= Z; y *= Z; } const n = Math.max(1, Math.round(s * FPS)), x0 = mx, y0 = my; for (let i = 1; i <= n; i++) { let k = i / n; if (ease) k = k * k * (3 - 2 * k); mx = x0 + (x - x0) * k; my = y0 + (y - y0) * k; await p.mouse.move(mx, my); await shot(); } }
  async function box(sel) { const r = await p.locator(sel).first().boundingBox(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }
  const caption = (text, dur, sub) => cap.push({ t: T(), dur, text, sub });
  const sfx = (k) => ev.push({ t: T(), k });
  // A: follow
  await p.mouse.move(mx, my); await wait(0.6);
  caption('IT FOLLOWS YOU', 3.2);
  await glide(380, 520, 1.2); await glide(640, 560, 1.0); await glide(160, 380, 0.9); await wait(0.9);
  // B: clicks
  caption('CLICK = SLAP', 3.6);
  await glide(300, 420, 0.5); await wait(0.6);
  sfx('slap'); await p.mouse.down(); await wait(0.08); await p.mouse.up(); await wait(0.9);
  sfx('slap'); await p.mouse.down({ button: 'right' }); await p.mouse.up({ button: 'right' }); await wait(0.9);
  sfx('slam'); await p.mouse.down({ button: 'middle' }); await p.mouse.up({ button: 'middle' }); await wait(1.0);
  // C: yarn
  const yb = await p.evaluate(() => { const m = document.getElementById('moves').getBoundingClientRect(); return { x: innerWidth * 0.22, y: m.top - 16 }; });
  caption('IT HAS HOBBIES', 4.6);
  await glide(yb.x, yb.y, 0.7, true, true); await p.mouse.down(); await glide(620, 380, 0.9); await glide(700, 440, 0.6); await wait(0.4); await p.mouse.up(); await glide(600, 250, 0.5); await wait(2.6);
  // D: volume
  caption('VOLUME UP', 1.3); 
  await glide(520, 470, 0.5); await wait(0.5);
  for (let i = 0; i < 3; i++) { sfx('meow' + i); await p.keyboard.press('ArrowUp'); await wait(i < 2 ? 0.55 : 1.1); }
  caption('= LOUDER MEOW. SORRY.', 1.8);
  await wait(0.6);
  // E: shake hard
  caption("DON'T SHAKE THE CAT", 3.8);
  for (let i = 0; i < 9; i++) { await glide(i % 2 ? 400 : 660, 470 + (i % 3) * 6, 0.033, false); if (i === 3) await p.evaluate(() => { if (__cat.act !== 'spinFall') __game.hard(); }); }
  sfx('crash'); await glide(530, 470, 0.2); await wait(3.0);
  // F: switch cats
  caption('7 WEIRD CATS', 4.4);
  for (const s of ['rusty', 'lucky', 'tux', 'stereo', 'hypno', 'glitch', 'beanie']) {
    const c = await box(`#cats [data-s="${s}"]`); await p.mouse.click(c.x, c.y); sfx('poof'); await wait(0.05); await p.mouse.move(360, 300); mx = 360; my = 300; await wait(0.5);
  }
  await glide(540, 470, 0.5); await wait(0.4);
  // G: sprite sheet
  const ts = await box('nav.tabs a[href="#sheet"]'); await p.mouse.click(ts.x, ts.y); sfx('tick');
  caption('16 MOVES', 1.6, 'x 8 DIRECTIONS'); await wait(1.6);
  for (let i = 0; i < 20; i++) { await p.mouse.wheel(0, 40); await shot(); }
  await wait(0.5);
  const card = await box('.card[data-c="spinFall"]'); await p.mouse.click(card.x, card.y); sfx('tick');
  caption('EVERY FRAME', 1.8, 'NEW PIXEL ART'); await wait(1.9);
  // H: mechanism
  const tm = await box('nav.tabs a[href="#mechanism"]'); await p.mouse.click(tm.x, tm.y); sfx('tick');
  const ch = await box('#clips [data-c="purrTurn"]'); await p.mouse.click(ch.x, ch.y);
  const bo = await box('#bones'); await p.mouse.click(bo.x, bo.y);
  caption('A REAL SKELETON', 1.8, 'KIND OF'); await wait(1.9);
  const cr = await box('#clips [data-c="roll"]'); await p.mouse.click(cr.x, cr.y); await wait(1.4);
  // I: rest
  const tp = await box('nav.tabs a[href="#play"]'); await p.mouse.click(tp.x, tp.y); await wait(0.15); mx = tp.x; my = tp.y; await glide(360, 330, 0.5, true, true); await wait(1.4);
  const rb = await box('[data-k="rest"]'); await p.mouse.click(rb.x, rb.y); 
  caption('PRODUCTIVITY: 0%', 3.4); await wait(3.8);
  fs.writeFileSync('/tmp/vid/meta.json', JSON.stringify({ frames: f, fps: FPS, ev, cap }));
  console.log('frames', f, errs.join('\n') || 'ok'); await b.close();
})();
