const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1, acceptDownloads: true, recordVideo: { dir: '/tmp/demo', size: { width: 1280, height: 720 } } });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8811/', { waitUntil: 'networkidle' });
  // fake cursor
  await p.addStyleTag({ content: `#fc{position:fixed;z-index:9999;width:26px;height:26px;pointer-events:none;left:0;top:0;transform:translate(640px,400px);transition:transform .55s cubic-bezier(.4,0,.2,1)}
  #fc svg{filter:drop-shadow(0 2px 3px rgba(0,0,0,.7))} #fc.down svg{transform:scale(.82)} .top-nav,.wallet{visibility:hidden}` });
  await p.evaluate(() => { const d = document.createElement('div'); d.id = 'fc'; d.innerHTML = '<svg width="26" height="26" viewBox="0 0 16 16"><path d="M1 1 L1 13 L4 10 L6.5 15 L8.5 14 L6 9 L10.5 9 Z" fill="#fff" stroke="#000" stroke-width="1"/></svg>'; document.body.appendChild(d); });
  const W = (ms) => p.waitForTimeout(ms);
  await p.addStyleTag({ content: `#card{position:fixed;inset:0;z-index:9998;pointer-events:none;background:#0c0d0f;display:grid;place-content:center;justify-items:center;gap:22px;text-align:center;opacity:0;transition:opacity .45s}
  #card.on{opacity:1} #card img.l{height:64px} #card h1{margin:0;font:700 76px/1.05 'Pixelify Sans';color:#f6f7f5;text-shadow:-3px 0 rgba(255,69,58,.55),3px 0 rgba(0,234,219,.5)}
  #card p{margin:0;font:400 20px/1.2 Silkscreen;color:#ffe900;text-transform:uppercase;letter-spacing:.06em} #card .pets{display:flex;gap:14px} #card .pets span{width:110px;aspect-ratio:192/208;background:var(--s) 0 0/600% 100% no-repeat;image-rendering:pixelated;animation:think 1s steps(6) infinite}
  #card .bar{width:420px;height:4px;background:linear-gradient(100deg,#ff453a,#ff9f0a,#ffe900,#64ff00,#00eadb,#2f7dff)}` });
  const card = async (html, ms) => { await p.evaluate((h) => { let c = document.getElementById('card'); if (!c) { c = document.createElement('div'); c.id = 'card'; document.body.appendChild(c); } c.innerHTML = h; requestAnimationFrame(() => c.classList.add('on')); }, html); await W(ms); };
  const uncard = async () => { await p.evaluate(() => document.getElementById('card').classList.remove('on')); await W(500); };
  const move = async (sel, wait = 650) => { const bb = await p.locator(sel).first().boundingBox(); const x = bb.x + bb.width / 2, y = bb.y + bb.height / 2; await p.evaluate(([x, y]) => { document.getElementById('fc').style.transform = `translate(${x - 3}px,${y - 2}px)`; }, [x, y]); await W(wait); return { x, y }; };
  const click = async (sel, after = 700) => { await move(sel); await p.evaluate(() => document.getElementById('fc').classList.add('down')); await W(90); await p.locator(sel).first().click(); await p.evaluate(() => document.getElementById('fc').classList.remove('down')); await W(after); };
  const scrollTo = async (y) => { await p.evaluate((y) => window.scrollTo({ top: y, behavior: 'smooth' }), y); await W(900); };
  await card(`<img class="l" src="assets/logo.png" alt=""><h1>GIF Maker<br>PFP Maker</h1><div class="bar"></div><p>Make it move. Make it yours.</p>`, 2600);
  const top0 = await p.locator('#makers').evaluate(e => e.getBoundingClientRect().top + window.scrollY);
  await p.evaluate((y) => window.scrollTo(0, y), top0 + 80); await W(300);
  await uncard();
  // GIF maker
  const top = await p.locator('#makers').evaluate(e => e.getBoundingClientRect().top + window.scrollY);
  await click('#gpets [data-i="18"]', 900);   // smoke
  await click('#gmoves [data-move=vibe]', 1400);
  await click('#gbgs [data-i="1"]', 1500);    // pump
  await click('#gmoves [data-move=squad]', 1600);
  await click('#gt1', 200); await p.fill('#gt1', ''); await p.type('#gt1', 'wagmi', { delay: 90 });
  await click('#gt2', 200); await p.fill('#gt2', ''); await p.type('#gt2', 'we are all gonna mint', { delay: 60 }); await W(900);
  await click('#gpets [data-i="6"]', 600);    // glitch
  await click('#gmoves [data-move=float]', 600);
  await click('#gbgs [data-i="4"]', 1600);    // space
  await click('#gmoves [data-move=zoom]', 1700);
  await click('#gmoves [data-move=shake]', 400); await click('#gbgs [data-i="3"]', 1600); // sunburst rage
  await click('#gt1', 200); await p.fill('#gt1', ''); await p.type('#gt1', 'floor down 2%', { delay: 70 });
  await click('#gt2', 200); await p.fill('#gt2', ''); await p.type('#gt2', 'me:', { delay: 90 }); await W(1200);
  await click('#gdl', 1800);
  // PFP maker
  await click('.tabs [data-tab=pfp]', 300);
  await p.evaluate((y) => window.scrollTo({ top: y, behavior: 'smooth' }), top0 + 80); await W(900);
  await click('#pcats [data-i="3"]', 1100);
  await click('#pcats [data-i="0"]', 1100);
  await click('#pcats [data-i="9"]', 1100);
  await click('#prings [data-ring=white]', 800);
  await click('#prings [data-ring=glow]', 900);
  await click('#prings [data-ring=rainbow]', 900);
  await click('#pdl', 1500);
  await card(`<div class="pets"><span style="--s:url('assets/pets/glitch-think.png')"></span><span style="--s:url('assets/pets/smoke-think.png')"></span><span style="--s:url('assets/pets/beanie-think.png')"></span><span style="--s:url('assets/pets/lucky-think.png')"></span></div><h1>Holders only.</h1><div class="bar"></div><p>Soon on weirdcats.xyz</p><img class="l" src="assets/logo.png" alt="" style="height:44px">`, 3800);
  await ctx.close(); await b.close();
})();
