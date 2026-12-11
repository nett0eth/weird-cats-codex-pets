const { chromium } = require('playwright'); const fs = require('fs');
const [,, name, url, dur, vw] = process.argv; const VW = +(vw||1920), VH = VW*9/16;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
  await p.goto('http://localhost:8811/' + url); await p.waitForTimeout(4500);
  const dir = '/home/user/hs/cap/' + name; fs.mkdirSync(dir, { recursive: true });
  const log = []; const t0 = Date.now(); let run = true; let k = 0;
  const cdp = await p.context().newCDPSession(p);
  cdp.on('Page.screencastFrame', async (e) => { const t = Date.now() - t0; fs.writeFileSync(`${dir}/${String(k).padStart(5,'0')}.jpg`, Buffer.from(e.data, 'base64')); log.push([k, t]); k++; cdp.send('Page.screencastFrameAck', { sessionId: e.sessionId }).catch(()=>{}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 90, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  const shoot = Promise.resolve();
  const W = (ms) => p.waitForTimeout(ms);
  const clicks = [];
  const click = async (sel) => { const el = p.locator(sel).first(); const bb = await el.boundingBox(); if (bb) { const x = bb.x + bb.width/2, y = bb.y + bb.height/2; clicks.push([Date.now()-t0, x, y]); await p.mouse.move(x, y, { steps: 8 }); await el.click(); } else console.log('miss', sel); };
  const mclick = async (x, y) => { clicks.push([Date.now()-t0, x, y]); await p.mouse.move(x, y, { steps: 8 }); await p.mouse.click(x, y); };
  if (name === 'district') {
    await W(300); await click('button:has-text("Your cat")'); await W(700);
    await click('#holder-connect'); await W(700);
    await click('#holder-grid button[data-id="270"]'); await W(900);
    await click('#holder-walk'); await W(1200);
    await mclick(1140, 705); await W(1600); await mclick(780, 450); await W(1600); await mclick(1350, 570); await W(1500);
  } else {
    await W(300); await click('#holderBtn'); await W(700);
    await click('#hConnect'); await W(700);
    await click('#hGrid [data-id="94"]'); await W(900);
    await click('#hPlushify'); await W(+dur);
  }
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(dir + '/log.json', JSON.stringify({ frames: log, clicks }));
  console.log(name, k, 'frames', (Date.now()-t0)/1000, 's');
  await b.close();
})();
