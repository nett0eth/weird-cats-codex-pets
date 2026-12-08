// Knock It Off: deterministic game rules. Same rules run on the server (api/arcade.php, kio_replay)
// to check a submitted run from its seed and tap ticks. Visual effects never touch this file.
(function (root) {
  const TICK = 1 / 120, ZONE_X = 286, ZONE_W = 34, ARRIVE = 336, COOL = 0.16;
  // [key, points, map width in pixels]; item width on screen = (map width + 2) * 5
  const ITEM = {
    mug: [10, 11], plant: [15, 12], phone: [20, 8], glass: [25, 9], duck: [10, 11], wallet: [30, 10], globe: [40, 11],
    ticket: [50, 14], cuke: [0, 14]
  };
  const NORMAL = ['mug', 'plant', 'phone', 'glass', 'duck', 'wallet', 'globe'];
  const USD = { mug: 14, plant: 35, phone: 899, glass: 22, duck: 6, wallet: 149, globe: 60 };
  function rng(seed) {
    let x = (seed >>> 0) || 0x9e3779b9;
    return () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; };
  }
  function Sim(seed, ev) {
    const r = rng(seed), s = this;
    ev = ev || {};
    s.tick = 0; s.score = 0; s.lives = 9; s.combo = 0; s.mult = 1; s.bestCombo = 0; s.knocked = 0; s.usd = 0;
    s.speed = 150; s.items = []; s.spawnIn = 0.6; s.cool = 0; s.count = 0; s.over = false; s.uid = 0;
    const width = (k) => (ITEM[k][1] + 2) * 5;
    const lose = (why, o) => { s.lives--; s.combo = 0; s.mult = 1; if (ev.lose) ev.lose(why, o); if (s.lives <= 0) { s.over = true; if (ev.over) ev.over(); } };
    function spawn() {
      const v = r(); let k;
      if (s.count > 4 && v < 0.09) k = 'ticket';
      else if (s.count > 8 && v < 0.17) k = 'cuke';
      else k = NORMAL[Math.floor(r() * Math.min(NORMAL.length, 3 + s.count / 6))];
      const w = width(k), o = { id: ++s.uid, k, w, x: -w };
      s.items.push(o); s.count++;
      const gap = Math.max(105, 240 - s.count * 2.2) + r() * 120;
      s.spawnIn = gap / s.speed;
      if (ev.spawn) ev.spawn(o);
    }
    function tap() {
      if (s.cool > 0) return false;
      s.cool = COOL;
      let best = null, bd = 1e9;
      const zc = ZONE_X + ZONE_W / 2;
      for (const o of s.items) { const d = Math.abs(o.x + o.w / 2 - zc); if (d <= ZONE_W / 2 + o.w / 2 && d < bd) { bd = d; best = o; } }
      if (!best) { s.combo = 0; s.mult = 1; if (ev.whiff) ev.whiff(); return true; }
      s.items = s.items.filter((i) => i !== best);
      if (best.k === 'ticket' || best.k === 'cuke') { if (ev.swat) ev.swat(best, false, 0); lose(best.k, best); return true; }
      const perfect = bd < 9;
      s.combo++; if (s.combo > s.bestCombo) s.bestCombo = s.combo;
      s.mult = Math.min(5, 1 + Math.floor(s.combo / 5));
      const p = ITEM[best.k][0] * (perfect ? 2 : 1) * s.mult;
      s.score += p; s.knocked++; s.usd += USD[best.k];
      s.speed = Math.min(440, 150 + s.knocked * 6.5);
      if (ev.swat) ev.swat(best, perfect, p);
      return true;
    }
    // one fixed step; returns true if a tap was accepted on this tick
    s.step = (tapped) => {
      if (s.over) return false;
      s.tick++;
      s.cool -= TICK;
      let used = false;
      if (tapped) used = tap();
      if (s.over) return used;
      s.spawnIn -= TICK;
      if (s.spawnIn <= 0) spawn();
      const keep = [];
      for (const o of s.items) {
        o.x += s.speed * TICK;
        if (o.x + o.w / 2 > ARRIVE) {
          if (o.k === 'ticket') { const b = 50 * s.mult; s.score += b; if (ev.arrive) ev.arrive(o, b); }
          else if (o.k === 'cuke') { if (ev.arrive) ev.arrive(o, 0); }
          else { if (ev.arrive) ev.arrive(o, -1); lose('bonk', o); }
          if (s.over) { s.items = []; return used; }
        } else keep.push(o);
      }
      s.items = keep;
      return used;
    };
  }
  const API = { Sim, TICK, ZONE_X, ZONE_W, ARRIVE, ITEM, NORMAL, rng };
  if (typeof module !== 'undefined') module.exports = API; else root.KIO = API;
})(this);
