const L = require('./lib.js');
(async () => { const A = await L.open('http://localhost:8765/make/', 's4', { mx: 760, my: 560 });
 await A.f(2); await A.arrive('#connect', 30, 12); await A.until(75); await A.close(); })();
