const {chromium}=require('playwright');
const FPS=30, DUR=20*60/140; // 20 beats
// mouse script: [t, x, y] keyframes (eased), plus actions
const K=[[0,640,470],[0.3,640,470],[1.25,1205,95],[1.6,1214,82],[2.9,1214,82],[3.55,700,330],[6.55,700,345]];
const SHAKE0=6.6, SHAKE1=7.45;
const ACT=[[2.25,'sel'],[2.3,'click'],[2.5,'click'],[4.75,'rclick'],[5.4,'wheel'],[5.6,'wheel'],[5.8,'wheel'],[6.0,'wheel'],[6.2,'wheel']];
const sm=k=>k*k*(3-2*k);
function pos(t){
  if(t>=SHAKE0&&t<SHAKE1){const k=(t-SHAKE0);return [700+Math.sin(k*2*Math.PI*6)*130,345+Math.sin(k*2*Math.PI*3)*12];}
  if(t>=SHAKE1) return [700,345];
  for(let i=0;i<K.length-1;i++){const [a,x1,y1]=K[i],[b,x2,y2]=K[i+1];if(t<=b){const k=sm((t-a)/(b-a));return [x1+(x2-x1)*k,y1+(y2-y1)*k];}}
  return K[K.length-1].slice(1);
}
(async()=>{
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.clock.install({time:new Date('2026-12-26T12:00:00Z')});
  await p.goto('http://127.0.0.1:8812/deskmac.html');await p.waitForTimeout(1500);await p.clock.pauseAt(new Date('2026-12-26T12:00:10Z'));await p.clock.runFor(500);await p.waitForTimeout(300);
  const n=Math.round(DUR*FPS);let done=new Set();
  for(let i=0;i<n;i++){const t=i/FPS;const [x,y]=pos(t);await p.mouse.move(x,y);
    for(const [ta,a] of ACT){if(t>=ta&&!done.has(ta)){done.add(ta);
      if(a==='sel')await p.evaluate(()=>sel('q4'));
      if(a==='click'){await p.mouse.down();await p.mouse.up();}
      if(a==='rclick'){await p.mouse.down({button:'right'});await p.mouse.up({button:'right'});}
      if(a==='wheel')await p.mouse.wheel(0,160);}}
    await p.clock.runFor(1000/FPS);
    await p.screenshot({path:`/home/user/vid5/deskmac/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
  console.log('frames',n);await b.close();})();
