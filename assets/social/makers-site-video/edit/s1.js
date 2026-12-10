const L = require('./lib.js');
(async () => { const A = await L.open('http://localhost:8765/hook/?id=45&bg=%23b3fa03&hx=0.4994&hy=0.3488', 's1', { mx: 1180, my: 120 });
 // head centre about (909, 251)
 await A.f(4);
 await A.path([[1180,330],[1040,560],[760,470],[680,220],[900,60],[1150,160],[1190,440],[900,600],[640,380],[520,300]], 86);
 await A.path([[700,560],[1000,600],[1200,360],[1100,140]], 30);
 await A.close(); })();
