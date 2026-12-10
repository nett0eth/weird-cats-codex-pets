const L = require('./lib.js');
(async () => { const A = await L.open('http://localhost:8765/make/', 's6', { mx: 420, my: 560 });
 const P = A.page; A.rec = false; await A.click('#connect', 2); await A.f(20); await P.evaluate(() => scrollTo(0, 306)); await A.f(4); A.rec = true;
 await A.f(1);
 await A.arrive('.tabs [data-tab=pfp]', 15, 10);
 await A.arrive('#pcats button[data-i="1"]', 30);
 await A.arrive('#pcats button[data-i="2"]', 45);
 await A.arrive('#prings [data-ring=white]', 60);
 await A.arrive('#prings [data-ring=glow]', 75);
 await A.arrive('#prings [data-ring=rainbow]', 90);
 await A.arrive('#pcats button[data-i="0"]', 105);
 // zoom slider drag
 const b = await P.locator('#pzoom').boundingBox(); const y = b.y + b.height / 2, x0 = b.x + b.width * 0.4;
 await A.to(x0, y, 8); await P.mouse.down(); await A.f(1); await A.to(b.x + b.width * 0.72, y, 12); await A.to(b.x + b.width * 0.5, y, 8); await P.mouse.up(); await A.f(1);
 const [x, yy] = await A.center('#pdlc'); await A.to(x, yy, 9);
 console.log('before dl', A.n);
 const dl = P.waitForEvent('download'); await P.mouse.down(); await A.f(1); await P.mouse.up(); await A.f(1);
 const d = await dl; await d.saveAs('/home/user/mk/cap/s6.png');
 await A.f(20); await A.close(); })();
