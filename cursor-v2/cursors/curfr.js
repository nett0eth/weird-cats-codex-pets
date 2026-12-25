const { chromium } = require('playwright'); const fs=require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
await p.goto('http://localhost:8766/test.html?clips=idle&n=1');
const out = await p.evaluate(() => { const r = R.renderer(); const o = {};
  const plan = { idle: ['idle', 16], busy: ['loading', 16], link: ['leftPaw', 12], help: ['meow', 16] };
  for (const s of Object.keys(R.SKINS)) { o[s] = {};
    for (const k in plan) { const [clip, n] = plan[k]; const C = R.C[clip]; o[s][k] = [];
      for (let i = 0; i < n; i++) { const p = R.sample(clip, C.loop ? C.dur * i / n : C.dur * i / n); p.fx.loud = 0.5; const { canvas } = r.draw(p, s, R.yawFor(-1, 1)); o[s][k].push(canvas.toDataURL()); } } }
  return o; });
fs.mkdirSync('/tmp/cur', { recursive: true });
for (const s in out) for (const k in out[s]) out[s][k].forEach((d, i) => fs.writeFileSync(`/tmp/cur/${s}_${k}_${String(i).padStart(2,'0')}.png`, Buffer.from(d.split(',')[1], 'base64')));
await b.close(); console.log('ok'); })();
