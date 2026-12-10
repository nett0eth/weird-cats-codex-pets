const L = require('./lib.js');
(async () => { const A = await L.open('http://localhost:8765/', 's3', { mx: 900, my: 200 });
 A.rec = false; await A.page.evaluate(() => { const e = document.querySelector('#rv-find'); const r = e.getBoundingClientRect(); scrollTo(0, scrollY + document.querySelector('.rv-big').getBoundingClientRect().top - 90); }); await A.page.waitForTimeout(600); await A.f(3); A.rec = true;
 await A.f(1);
 await A.click('.rv-inp', 12, 1);                    // ~f14
 await A.until(18); await A.type('.rv-inp', '94', 6); // keys 18,23,28
 await A.arrive('.rv-form button', 45, 8);          // click on beat 45
 await A.page.waitForTimeout(700); await A.f(3);
 const [cx, cy] = await A.center('.rv-big');
 await A.path([[cx + 60, cy - 220], [cx + 250, cy - 60], [cx + 200, cy + 180], [cx - 40, cy + 240], [cx - 260, cy + 60], [cx - 220, cy - 180], [cx + 20, cy - 250], [cx + 270, cy - 40], [cx + 120, cy + 200]], 120 - A.n);
 await A.close(); })();
