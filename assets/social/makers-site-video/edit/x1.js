const L = require('./lib.js');
(async () => { const A = await L.open('http://localhost:8765/make/', 'x1'); const P = A.page; A.rec = false;
 await A.click('#connect', 2); await A.f(20);
 const gif = async (name, pet, move, bg, t1, t2) => {
   await P.evaluate(([pet, move, bg, t1, t2]) => { document.querySelector(`#gpets button[data-i="${pet}"]`).click(); document.querySelector(`#gmoves [data-move=${move}]`).click(); document.querySelector(`#gbgs button[title="${bg}"]`).click();
     for (const [id, v] of [['gt1', t1], ['gt2', t2]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input')); } }, [pet, move, bg, t1, t2]);
   await A.f(5); const dl = P.waitForEvent('download'); await P.evaluate(() => document.querySelector('#gdl').click());
   for (let i = 0; i < 6; i++) { await A.f(2); await P.waitForTimeout(300); } const d = await dl; await d.saveAs(`/home/user/mk/cap/${name}.gif`); await A.f(3); };
 await gif('g_a', 0, 'shake', 'This is fine', 'me checking the floor', 'every 4 minutes');
 await gif('g_b', 2, 'float', 'Space (animated)', 'gm', 'from the floor');
 await gif('g_c', 0, 'hop', 'Disco stage', 'holding', 'like it owes me money');
 await P.evaluate(() => document.querySelector('.tabs [data-tab=pfp]').click()); await A.f(3);
 for (const i of [1, 2]) { await P.evaluate((i) => document.querySelector(`#pcats button[data-i="${i}"]`).click(), i); await A.f(5); const dl = P.waitForEvent('download'); await P.evaluate(() => document.querySelector('#pdlc').click()); await A.f(2); const d = await dl; await d.saveAs(`/home/user/mk/cap/p_${i}.png`); }
 await A.close(); })();
