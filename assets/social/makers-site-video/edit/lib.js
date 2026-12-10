// frame-accurate capture: virtual time + screenshot per frame
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const FPS = 30;
exports.open = async (url, name, opt = {}) => {
  const dir = path.join('/home/user/mk/cap', name); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: opt.w || 1280, height: opt.h || 720 }, deviceScaleFactor: opt.dsf || 3 });
  const page = await ctx.newPage();
  await page.route(/fonts\.googleapis\.com/, r => r.fulfill({ contentType: 'text/css', body: fs.readFileSync('/home/user/mk/site/fonts/fonts.css', 'utf8').replace(/\/fonts\//g, 'http://localhost:8765/fonts/') }));
  await page.route(/fonts\.gstatic\.com|opensea|giphy\.com|x\.com/, r => r.abort());
  if (opt.routes) await opt.routes(page);
  await page.route(/\/reveal\/metadata\//, async r => { const id = r.request().url().split('/').pop(); const j = JSON.parse(fs.readFileSync('/home/user/mk/site/reveal/metadata/' + id, 'utf8')); j.image = 'http://localhost:8765/reveal/images/' + id + '.png'; r.fulfill({ contentType: 'application/json', body: JSON.stringify(j) }); });
  await page.addInitScript(() => {
    let s = 1234567; Math.random = () => { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296; };
    window.ethereum = { request: async ({ method }) => method === 'eth_requestAccounts' ? ['0x7a3f09b2c41d8e55a0b6f3d2c9e8174a6b5c0de1'] : '0x' };
    addEventListener('DOMContentLoaded', () => {
      const c = document.createElement('div'); c.id = '__cur';
      c.style.cssText = 'position:fixed;left:0;top:0;width:24px;height:32px;z-index:2147483647;pointer-events:none;transform:translate(-100px,-100px);image-rendering:pixelated;background:url("data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 16" shape-rendering="crispEdges"><path d="M0 0v14h1v-1h1v-1h1v-1h1v2h1v2h1v1h2v-1h-1v-2h-1v-2h4v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1z" fill="#000"/><path d="M1 2v10h1v-1h1v-1h2v2h1v2h1v1h1v-1h-1v-2h-1v-2h3v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1h-1v-1z" fill="#fff"/></svg>') + '") no-repeat 0 0/100% 100%';
      document.documentElement.appendChild(c);
      addEventListener('mousemove', e => { c.style.transform = `translate(${e.clientX}px,${e.clientY}px)`; }, true);
    });
  });
  await page.clock.install({ time: new Date('2026-12-10T18:00:00Z') });
  await page.goto(url); await page.waitForLoadState('networkidle'); await page.evaluate(() => document.fonts.ready); await page.addStyleTag({ content: '#demo{display:none!important} html{scroll-behavior:auto!important} ::-webkit-scrollbar{display:none}' });
  let n = 0, mx = opt.mx ?? 640, my = opt.my ?? 500, T = 0; const log = [];
  const tick = async () => { T += 1000 / FPS; await page.clock.runFor(1000 / FPS);
    await page.evaluate((T) => { const M = window.__am || (window.__am = new WeakMap());
      for (const a of document.getAnimations()) { if (!M.has(a)) { M.set(a, T - (a.currentTime || 0)); a.pause(); } try { a.currentTime = T - M.get(a); } catch (e) {} } }, T); };
  const A = {
    page, rec: true, dir, get n() { return n; }, get pos() { return [mx, my]; },
    async until(fr) { if (n < fr) await A.f(fr - n); else if (n > fr) console.log('LATE', fr, n); },
    async arrive(sel, fr, k = 9) { await A.until(fr - k - 1); await A.click(sel, k, 1); },
    async scroll(y, k = 8) { const y0 = await page.evaluate(() => scrollY); for (let i = 1; i <= k; i++) { const u = i / k, e = u < .5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2; await page.evaluate(v => scrollTo(0, v), y0 + (y - y0) * e); await page.mouse.move(mx, my); await A.f(1); } },
    async f(k = 1) { for (let i = 0; i < k; i++) { await tick(); if (!A.rec) continue; await page.screenshot({ path: path.join(dir, String(n).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 94 }); log.push([n, mx, my]); n++; } },
    async act(fn) { await fn(); await A.f(1); },
    async to(x, y, k = 12, ease = true) { const x0 = mx, y0 = my; for (let i = 1; i <= k; i++) { let u = i / k; if (ease) u = u < .5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2; mx = x0 + (x - x0) * u; my = y0 + (y - y0) * u; await A.act(() => page.mouse.move(mx, my)); } },
    async path(pts, k) { // catmull-ish through points over k frames
      const P = [[mx, my], ...pts]; for (let i = 1; i <= k; i++) { const u = i / k * (P.length - 1), j = Math.min(P.length - 2, Math.floor(u)), t = u - j; const p0 = P[Math.max(0, j - 1)], p1 = P[j], p2 = P[j + 1], p3 = P[Math.min(P.length - 1, j + 2)];
        const cr = (a, b, c, d) => .5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t);
        mx = cr(p0[0], p1[0], p2[0], p3[0]); my = cr(p0[1], p1[1], p2[1], p3[1]); await A.act(() => page.mouse.move(mx, my)); } },
    async center(sel) { const b = await page.locator(sel).first().boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; },
    async goto(sel, k = 10) { const [x, y] = await A.center(sel); await A.to(x, y, k); },
    async click(sel, k = 10, hold = 2) { if (sel) await A.goto(sel, k); await A.act(() => page.mouse.down()); await A.f(hold); await A.act(() => page.mouse.up()); if (A.rec) log.push(['click', n]); },
    async type(sel, text, per = 2) { await A.act(() => page.locator(sel).focus()); for (const ch of text) { if (A.rec) log.push(['key', n]); await A.act(() => page.keyboard.type(ch)); await A.f(per - 1); } },
    async close() { fs.writeFileSync(path.join(dir, 'log.json'), JSON.stringify(log)); await browser.close(); console.log(name, n, 'frames'); },
  };
  return A;
};
