// Weird Cats Arcade: Knock It Off. Rules in kio-sim.js (KIO), sprites in arcade-assets.js (CATS, LOGO),
// config in window.ARC_CFG = { api, demo }. Visual effects use Math.random; game rules only use the seeded RNG.
{
const CFG = window.ARC_CFG || { api: 'api/arcade.php', demo: false };
const OPENSEA = 'https://opensea.io/collection/weirdcats-nft/overview';
const W = 480, H = 640, S = 2, CW = 192, CH = 208;
const DESK = 438, LANE = 462, FLOOR = 610, CATX = 372, ZONE_X = KIO.ZONE_X, ZONE_W = KIO.ZONE_W, ARRIVE = KIO.ARRIVE, TICK = KIO.TICK;
const ROW = { idle: 0, jump: 1, fail: 2, happy: 3, lookA: 4, lookB: 5 }, NF = { idle: 7, jump: 5, fail: 8, happy: 6 };
const $ = (id) => document.getElementById(id);
const cv = $('cv'), ctx = cv.getContext('2d'); ctx.imageSmoothingEnabled = false;
const LIMG = new Image(); LIMG.src = LOGO; $('logo').src = LOGO;
const short = (a) => a.slice(0, 6) + '…' + a.slice(-4);
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } } };

/* ---------- pixel items (map widths must match kio-sim.js) ---------- */
const PAL = { W: '#f6f7f5', R: '#ff453a', G: '#4fc23a', g: '#2b7a2e', O: '#d0703f', o: '#8a3f25', B: '#1b1e24', b: '#3a3f48', C: '#00eadb', L: '#bfe6ff', l: '#4fa8f0', Y: '#ffe900', y: '#d39a00', A: '#ff9f0a', S: '#a1a6ad', s: '#5d636c', K: '#0c0d0f', E: '#7a4a22', e: '#5a3416' };
const MAPS = {
  mug: ['...........', '..WWWWWW...', '..WRRRRW...', '..WWWWWWWW.', '..WWWWWW.W.', '..WWWWWW.W.', '..WRRRRWWW.', '..WWWWWW...', '..WWWWWW...', '...WWWW....'],
  plant: ['...G...G....', '..GgG.GgG...', '.GGgGGGgGG..', '..GGgGgGG...', '...GGgGG....', '....GgG.....', '..OOOOOOOO..', '..OooooooO..', '...OOOOOO...', '...OOOOOO...', '....OOOO....'],
  phone: ['.BBBBBB.', 'BbbbbbbB', 'BCCCCCCB', 'BCLCCCCB', 'BCCCCCCB', 'BCCCCLCB', 'BCCCCCCB', 'BCCCCCCB', 'BbbbbbbB', 'BbbSSbbB', '.BBBBBB.'],
  glass: ['.L.....L.', 'LW.....WL', 'L.......L', 'Ll.....lL', 'LlllllllL', 'LlLllllLL', 'LlllllllL', '.LlllllL.', '.LLLLLLL.'],
  duck: ['....YYYY...', '...YYKYYY..', '..AAYYYYY..', '...YYYYY...', '.YYYYYYYYYY', 'YYyYYYYYYYY', 'YyyyYYYYYY.', '.YYYYYYYYY.', '..YYYYYYY..'],
  wallet: ['..SSSSSS..', '.SsssssS..', '.SsKKKKsS.', '.SsKCCKsS.', '.SsKKKKsS.', '.SssssssS.', '.SsAssAsS.', '.SssssssS.', '.SSSSSSSS.', '...ssss...'],
  globe: ['...LLLLL...', '..LlWlllL..', '.LlllllWlL.', '.LllGGlllL.', '.LlGGGGllL.', '.LlllYllL..', '..LLLLLLL..', '...EEEEE...', '..EeeeeeE..', '..EEEEEEE..'],
  ticket: ['YYYYYYYYY.YYYY', 'YyyyyyyyY.YyyY', 'YyKKKKyyY.YyyY', 'YyyyyyyyY.YyyY', 'YyKKKyyyY.YyyY', 'YyyyyyyyY.YyyY', 'YYYYYYYYY.YYYY'],
  cuke: ['..GGGGGGGGG...', '.GgGGgGGgGGGg.', 'GGGGGGGGGGGGGG', '.GGgGGGgGGgGG.', '..GGGGGGGGGG..']
};
function sprite(map, sc) {
  const h = map.length, w = Math.max(...map.map((r) => r.length)), c = document.createElement('canvas');
  c.width = (w + 2) * sc; c.height = (h + 2) * sc; const x = c.getContext('2d');
  const at = (i, j) => map[j] && map[j][i] && map[j][i] !== '.';
  x.fillStyle = '#0c0d0f';
  for (let j = -1; j <= h; j++) for (let i = -1; i <= w; i++) { if (at(i, j)) continue; if (at(i - 1, j) || at(i + 1, j) || at(i, j - 1) || at(i, j + 1)) x.fillRect((i + 1) * sc, (j + 1) * sc, sc, sc); }
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = map[j][i]; if (k && k !== '.') { x.fillStyle = PAL[k] || '#fff'; x.fillRect((i + 1) * sc, (j + 1) * sc, sc, sc); } }
  return c;
}
const IMG = {};
for (const k in MAPS) { const img = sprite(MAPS[k], 5 * S); IMG[k] = { img, h: img.height / S, colors: [...new Set(MAPS[k].join('').replace(/\./g, ''))].map((c) => PAL[c]) }; }

/* ---------- audio ---------- */
let AC = null, muted = store.get('kio_mute', '0') === '1';
const muteB = $('mute'); const setMute = () => { muteB.textContent = muted ? 'Sound off' : 'Sound on'; muteB.setAttribute('aria-pressed', muted); }; setMute();
muteB.onclick = () => { muted = !muted; store.set('kio_mute', muted ? '1' : '0'); setMute(); };
function tone(f, d, type = 'square', v = .08, f2) { if (!AC || muted) return; const t = AC.currentTime, o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d); }
function noise(d, v = .15, hp = 800) { if (!AC || muted) return; const t = AC.currentTime, n = AC.sampleRate * d, b = AC.createBuffer(1, n, AC.sampleRate), a = b.getChannelData(0); for (let i = 0; i < n; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2; const s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = b; f.type = 'highpass'; f.frequency.value = hp; g.gain.value = v; s.connect(f).connect(g).connect(AC.destination); s.start(t); }
const SFX = { blip: () => tone(660, .08), swat: () => { noise(.09, .12, 2500); tone(380, .09, 'square', .05, 190); }, whiff: () => noise(.07, .06, 3500),
  crash: () => { noise(.25, .2, 500); tone(140, .18, 'triangle', .12, 60); }, perfect: () => { tone(880, .07); setTimeout(() => tone(1320, .1), 60); },
  hurt: () => tone(300, .3, 'sawtooth', .07, 80), ticket: () => [660, 880, 1100, 1320].forEach((f, i) => setTimeout(() => tone(f, .09, 'square', .06), i * 55)),
  scare: () => { tone(1200, .25, 'sawtooth', .06, 300); noise(.12, .1, 1500); }, over: () => [523, 392, 330, 262].forEach((f, i) => setTimeout(() => tone(f, .22, 'triangle', .1), i * 160)) };
const sfx = (k) => { if (AC && SFX[k]) SFX[k](); };
function unlock() { if (!AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { /* no audio */ } } if (AC && AC.state === 'suspended') AC.resume(); }

/* ---------- wallet + API ---------- */
let ME = null;                                  // { address, tokens, revealed }
const api = async (a, body) => {
  if (CFG.demo) return DEMO.api(a, body);
  const r = await fetch(`${CFG.api}?a=${a}`, body ? { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : { credentials: 'same-origin' });
  let j = {}; try { j = await r.json(); } catch (e) { /* not json */ }
  if (!r.ok) throw new Error(j.error || `error ${r.status}`);
  return j;
};
const hexUtf8 = (t) => '0x' + Array.from(new TextEncoder().encode(t), (b) => b.toString(16).padStart(2, '0')).join('');
const wmsg = (t, cls) => { const m = $('wmsg'); m.textContent = t; m.className = 'wmsg' + (cls ? ' ' + cls : ''); };
function setMe(j) {
  ME = j && j.address ? j : null;
  const b = $('wallet');
  if (!ME) { b.textContent = 'Connect wallet'; b.title = 'Holders join the weekly board'; }
  else { b.textContent = `${short(ME.address)} · ${ME.tokens.length} cat${ME.tokens.length === 1 ? '' : 's'}`; b.title = 'Sign out'; }
  renderPicks(); renderStatus();
}
$('wallet').addEventListener('click', async () => {
  if (ME) { try { await api('logout'); } catch (e) { /* ignore */ } setMe(null); wmsg('Signed out.'); return; }
  if (CFG.demo) { wmsg('Preview wallet connected. On the site this is one free signature, no gas.', 'ok'); setMe(await api('login', {})); return; }
  const eth = window.ethereum;
  if (!eth) { wmsg(/Android|iPhone|iPad/i.test(navigator.userAgent) ? 'Open this page in your wallet app’s browser (MetaMask, Rabby, Coinbase Wallet) to connect.' : 'No wallet found. Install MetaMask or Rabby, then reload.', 'bad'); return; }
  let addr;
  try { [addr] = await eth.request({ method: 'eth_requestAccounts' }); } catch (e) { wmsg('Connection cancelled.', 'bad'); return; }
  if (!addr) return;
  try {
    const { message } = await api('nonce');
    wmsg('Sign the message in your wallet. It is free: no transaction, no gas.');
    let signature;
    try { signature = await eth.request({ method: 'personal_sign', params: [hexUtf8(message), addr] }); } catch (e) { wmsg('Signature cancelled.', 'bad'); return; }
    wmsg('Checking your cats on Robinhood Chain…');
    const j = await api('login', { address: addr, message, signature });
    setMe(j);
    wmsg(j.tokens.length ? `Welcome in. ${j.tokens.length} Weird Cat${j.tokens.length === 1 ? '' : 's'} found. Your runs count on the board.` : 'No Weird Cat in this wallet. You can still play, the board is for holders.', j.tokens.length ? 'ok' : 'bad');
  } catch (e) { wmsg(e.message && !/^error \d/.test(e.message) ? e.message : 'Could not reach the server right now. Try again in a minute.', 'bad'); }
});
const holder = () => !!(ME && ME.tokens.length);
function renderStatus() {
  const el = $('rankinfo');
  if (holder()) el.innerHTML = '<b>Ranked run.</b> Your best score this week goes on the board.';
  else if (ME) el.innerHTML = `Practice run. <a href="${OPENSEA}" target="_blank" rel="noopener">Hold a Weird Cat</a> to join the board.`;
  else el.innerHTML = 'Practice run. Holders connect a wallet to join the weekly board.';
}

/* ---------- cats: Codex Pets + holder's own cats ---------- */
CATS.forEach((c) => { c.img = new Image(); c.img.src = c.src; c.kind = 'codex'; });
const TOK = new Map();                         // id -> { id, name, sprite } once the art is loaded
let catKey = store.get('kio_cat2', CATS[0].key);
const artUrl = (id) => CFG.demo ? DEMO.art(id) : `${CFG.api}?a=art&id=${id}`;
function loadToken(id) {
  if (TOK.has(id)) return TOK.get(id);
  const job = new Promise((ok) => {
    const art = new Image();
    art.onload = () => {
      // flat background flood-filled from the edges, as in the makers
      const w = art.naturalWidth, h = art.naturalHeight, c = document.createElement('canvas'); c.width = w; c.height = h;
      const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(art, 0, 0);
      const im = x.getImageData(0, 0, w, h), d = im.data, R0 = d[0], G0 = d[1], B0 = d[2];
      const near = (i) => Math.abs(d[i] - R0) + Math.abs(d[i + 1] - G0) + Math.abs(d[i + 2] - B0) <= 6;
      const bg = new Uint8Array(w * h), st = [];
      for (let i = 0; i < w; i++) st.push(i, (h - 1) * w + i); for (let j = 0; j < h; j++) st.push(j * w, j * w + w - 1);
      while (st.length) { const p = st.pop(); if (bg[p] || !near(p * 4)) continue; bg[p] = 1; const px = p % w; if (px > 0) st.push(p - 1); if (px < w - 1) st.push(p + 1); if (p >= w) st.push(p - w); if (p < w * (h - 1)) st.push(p + w); }
      let x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (let p = 0; p < w * h; p++) { if (bg[p]) { d[p * 4 + 3] = 0; continue; } const px = p % w, py = (p - px) / w; if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py; }
      if (x1 < 0) { ok(null); return; }
      x.putImageData(im, 0, 0);
      // scale to 190 logical px tall at 2x, keeping pixels square
      const th = 190 * S, k = th / (y1 - y0 + 1), sp = document.createElement('canvas');
      sp.width = Math.round((x1 - x0 + 1) * k); sp.height = th;
      const sx = sp.getContext('2d'); sx.imageSmoothingEnabled = k < 1; sx.imageSmoothingQuality = 'high';
      sx.drawImage(c, x0, y0, x1 - x0 + 1, y1 - y0 + 1, 0, 0, sp.width, sp.height);
      ok({ id, key: String(id), name: `#${id}`, kind: 'token', sprite: sp });
    };
    art.onerror = () => ok(null);
    art.src = artUrl(id);
  });
  TOK.set(id, job); return job;
}
let catObj = () => CATS.find((c) => c.key === catKey) || CATS[0];
const tokenCats = [];
async function renderPicks() {
  const box = $('picks'); box.innerHTML = '';
  tokenCats.length = 0;
  if (ME && ME.revealed) for (const id of ME.tokens.slice(0, 6)) { const t = await loadToken(id); if (t) tokenCats.push(t); }
  const list = [...tokenCats, ...CATS];
  if (!list.find((c) => c.key === catKey)) catKey = list[0].key;
  catObj = () => list.find((c) => c.key === catKey) || CATS[0];
  for (const c of list) {
    const b = document.createElement('button'); b.className = 'pick' + (c.kind === 'token' ? ' mine' : ''); b.type = 'button'; b.setAttribute('aria-pressed', c.key === catKey);
    const pc = document.createElement('canvas'); pc.width = 192; pc.height = 192; b.appendChild(pc);
    const t = document.createElement('span'); t.textContent = c.name; b.appendChild(t);
    b.onclick = () => { catKey = c.key; store.set('kio_cat2', c.key); [...box.children].forEach((x) => x.setAttribute('aria-pressed', x === b)); sfx('blip'); };
    box.appendChild(b);
    const x = pc.getContext('2d'); x.imageSmoothingEnabled = false;
    if (c.kind === 'token') { const sp = c.sprite, k = Math.min(176 / sp.height, 176 / sp.width); x.imageSmoothingEnabled = true; x.drawImage(sp, (192 - sp.width * k) / 2, 186 - sp.height * k, sp.width * k, sp.height * k); }
    else { const draw = () => x.drawImage(c.img, 0, 0, CW, CH, 0, -6, 192, 208); if (c.img.complete) draw(); else c.img.addEventListener('load', draw, { once: true }); }
  }
  $('mynote').hidden = !(holder() && !ME.revealed);
}

/* ---------- rules section ---------- */
$('rules').innerHTML = [['mug', 'Knock it all off', 'Mugs, phones, plants, snow globes. Tap when they reach the paw zone. Perfect timing doubles the points and builds a combo.'],
  ['ticket', 'Never the ticket', 'The golden ticket is yours. Let it slide in for a bonus. Swat it and you lose a life.'],
  ['cuke', 'Leave the cucumber', 'Every cat knows. Touch it and you jump out of your skin. Let it pass.']]
  .map((r) => `<div><canvas data-i="${r[0]}" width="96" height="96"></canvas><h3>${r[1]}</h3><p>${r[2]}</p></div>`).join('');
document.querySelectorAll('#rules canvas').forEach((c) => { const im = IMG[c.dataset.i].img, x = c.getContext('2d'); x.imageSmoothingEnabled = false; const k = Math.min(96 / im.width, 96 / im.height); x.drawImage(im, (96 - im.width * k) / 2, (96 - im.height * k) / 2, im.width * k, im.height * k); });

/* ---------- weekly board ---------- */
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
async function loadBoard() {
  const el = $('board');
  try {
    const j = await api('board');
    const left = Math.max(0, j.ends * 1000 - Date.now()), d = Math.floor(left / 864e5), h = Math.floor(left % 864e5 / 36e5);
    $('bends').textContent = `Resets Monday 00:00 UTC · ${d}d ${h}h left`;
    el.innerHTML = j.rows.length ? j.rows.map((r) => `<li${ME && short(ME.address) === r.wallet ? ' class="me"' : ''}><span class="rk">${r.rank}</span><span class="wl">${esc(r.wallet)}</span><span class="ct">${esc(/^\d+$/.test(r.cat) ? '#' + r.cat : r.cat)}</span><b>${Number(r.score).toLocaleString('en-US')}</b></li>`).join('')
      : '<li class="empty">No runs yet this week. First score takes #1.</li>';
    $('bsample').hidden = !j.sample;
  } catch (e) { el.innerHTML = '<li class="empty">Board unavailable right now.</li>'; }
}

/* ---------- game state ---------- */
let state = 'menu', G = null, SIM = null, best = +store.get('kio_best', 0) || 0, pendingTap = false, acc = 0;
const bestm = $('bestm'); const showBest = () => bestm.textContent = best ? `Your best on this device: ${best.toLocaleString('en-US')}` : ''; showBest();
const pop = (x, y, txt, col = '#fff', size = 22) => G.pops.push({ x, y, txt, col, size, t: 0 });
const setCat = (a) => { G.cat.anim = a; G.cat.at = 0; };
const EV = {
  swat(o, perfect, p) {
    setCat('jump'); G.cat.lunge = 1; sfx('swat');
    G.flying.push({ k: o.k, x: o.x, y: LANE, vx: -40 + Math.random() * 120, vy: -260 - Math.random() * 90, rot: 0, vr: (Math.random() < .5 ? -1 : 1) * (7 + Math.random() * 6), sc: 1 });
    if (!p) return;
    if (perfect) { sfx('perfect'); pop(o.x + 10, LANE - 56, 'PERFECT', '#00eadb', 22); if (SIM.combo % 5 === 0) setTimeout(() => { if (G && SIM && !SIM.over) setCat('happy'); }, 220); }
    pop(o.x + 10, LANE - 30, '+' + p, '#ffe900', 20);
  },
  whiff() { setCat('jump'); G.cat.lunge = 1; sfx('whiff'); if (G.lastCombo > 0) pop(CATX - 70, 380, 'WHIFF', '#a1a6ad', 18); },
  lose(why, o) {
    if (why === 'ticket') pop(o.x, LANE - 50, 'NOT THE TICKET!', '#ffe900', 22);
    else if (why === 'cuke') { pop(o.x, LANE - 50, 'CUCUMBER!!', '#64ff00', 24); sfx('scare'); }
    else pop(ARRIVE - 10, LANE - 60, 'BONK', '#ff453a', 26);
    G.shake = 10; G.flash = .25; setCat('fail'); sfx('hurt');
  },
  arrive(o, b) {
    if (b > 0) { pop(ARRIVE - 10, LANE - 60, 'TICKET KEPT +' + b, '#ffe900', 20); sfx('ticket'); setCat('happy'); }
    else if (b === 0) pop(ARRIVE - 10, LANE - 60, 'phew', '#64ff00', 18);
    for (let i = 0; i < 6; i++) G.parts.push({ x: ARRIVE, y: LANE - 10, vx: (Math.random() - .5) * 80, vy: -80 - Math.random() * 60, s: 3, c: '#a1a6ad', life: .4 });
  },
  over() { setTimeout(gameOver, 650); }
};
async function start() {
  unlock(); sfx('blip');
  const btns = [$('play'), $('again')]; btns.forEach((b) => b.disabled = true);
  let seed = (Math.random() * 4294967296) >>> 0, run = null;
  if (holder()) {
    try { const j = await api('start', { cat: catKey }); seed = j.seed; run = j.run; }
    catch (e) { wmsg(`${e.message} This run is practice only.`, 'bad'); }
  }
  btns.forEach((b) => b.disabled = false);
  G = { run, taps: [], cat: { anim: 'idle', at: 0, lunge: 0 }, flying: [], parts: [], debris: [], pops: [], shake: 0, flash: 0, lastCombo: 0, t: 0 };
  SIM = new KIO.Sim(seed, EV); acc = 0; pendingTap = false;
  $('menu').hidden = true; $('over').hidden = true; state = 'play';
  $('cab').scrollIntoView({ block: 'center', behavior: 'smooth' });
}
function tap() { if (state === 'play' && SIM && !SIM.over) pendingTap = true; }
const cab = $('cab');
cab.addEventListener('pointerdown', (e) => { if (e.target.closest('.ov,button,a')) return; e.preventDefault(); unlock(); tap(); });
addEventListener('keydown', (e) => { if ((e.code === 'Space' || e.code === 'Enter') && state === 'play') { e.preventDefault(); unlock(); tap(); } });
$('play').onclick = start; $('again').onclick = start;
$('swap').onclick = () => { $('over').hidden = true; $('menu').hidden = false; state = 'menu'; };
$('copy').onclick = async (e) => {
  const t = `My Weird Cat knocked ${SIM.knocked} ${SIM.knocked === 1 ? 'thing' : 'things'} off the desk. Score ${SIM.score.toLocaleString('en-US')}. Damage to the human: $${SIM.usd.toLocaleString('en-US')}. Weird Cats Arcade: Knock It Off`;
  try { await navigator.clipboard.writeText(t); e.target.textContent = 'Copied'; } catch (_) { e.target.textContent = 'Copy blocked'; }
  setTimeout(() => e.target.textContent = 'Copy result', 1600);
};
async function gameOver() {
  if (state !== 'play') return;
  state = 'over'; sfx('over');
  if (SIM.score > best) { best = SIM.score; store.set('kio_best', best); }
  showBest();
  $('otitle').textContent = SIM.score >= best && SIM.score > 0 ? 'NEW BEST' : 'NINE LIVES GONE';
  $('orank').textContent = G.run ? 'Sending your run to the board…' : (holder() ? 'Practice run, not on the board.' : 'Practice run. Holders join the weekly board.');
  $('card').src = card();
  $('over').hidden = false;
  if (G.run) {
    try {
      const j = await api('submit', { run: G.run, taps: G.taps });
      $('orank').textContent = `On the board: #${j.rank} this week · your best ${j.best.toLocaleString('en-US')}`;
      loadBoard();
    } catch (e) { $('orank').textContent = e.message; }
  }
}

/* ---------- score card ---------- */
function drawCatAt(x, c, cx, feetY, scale) {
  if (c.kind === 'token') { const sp = c.sprite; x.imageSmoothingEnabled = true; x.drawImage(sp, cx - sp.width / 2 * scale / S, feetY - sp.height * scale / S, sp.width * scale / S, sp.height * scale / S); x.imageSmoothingEnabled = false; }
  else x.drawImage(c.img, 0, 0, CW, CH, cx - CW / 2 * scale, feetY - c.foot * scale, CW * scale, CH * scale);
}
function card() {
  const c = document.createElement('canvas'); c.width = 1200; c.height = 675; const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
  x.fillStyle = '#0c0d0f'; x.fillRect(0, 0, 1200, 675);
  const gr = x.createLinearGradient(0, 0, 1200, 0); ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff', '#ff49cf'].forEach((k, i) => gr.addColorStop(i / 6, k));
  x.fillStyle = gr; x.fillRect(0, 0, 1200, 8); x.fillRect(0, 667, 1200, 8);
  x.fillStyle = '#111827'; x.fillRect(640, 8, 560, 659); x.fillStyle = '#7a4a22'; x.fillRect(640, 520, 560, 26); x.fillStyle = '#5a3416'; x.fillRect(640, 546, 560, 40);
  drawCatAt(x, catObj(), 920, 522, 2);
  for (const d of G.debris.slice(-60)) { x.fillStyle = d.c; x.fillRect(660 + ((d.x * 7) % 520), 600 + ((d.y * 3) % 56), 8, 8); }
  try { x.drawImage(LIMG, 56, 48, 300, 73); } catch (e) { /* logo not ready */ }
  x.fillStyle = '#a1a6ad'; x.font = '22px Silkscreen'; x.fillText('WEIRD CATS ARCADE', 58, 170);
  x.fillStyle = '#f6f7f5'; x.font = '700 72px "Pixelify Sans"'; x.fillText('KNOCK IT OFF', 56, 250);
  x.font = '120px Silkscreen'; x.fillStyle = '#ffe900'; x.fillText(SIM.score.toLocaleString('en-US'), 52, 400);
  x.fillStyle = '#f6f7f5'; x.font = '500 30px "Space Grotesk"'; x.fillText(`${SIM.knocked} ${SIM.knocked === 1 ? 'thing' : 'things'} knocked off the desk`, 58, 470);
  x.fillText(`Best combo ${SIM.bestCombo}  ·  played as ${catObj().kind === 'token' ? 'Weird Cat ' + catObj().name : catObj().name}`, 58, 512);
  x.fillStyle = '#a1a6ad'; x.fillText(`Damage to the human: $${SIM.usd.toLocaleString('en-US')}`, 58, 580);
  return c.toDataURL('image/png');
}

/* ---------- scene ---------- */
const bg = document.createElement('canvas'); bg.width = W * S; bg.height = H * S;
function paintBg() {
  const x = bg.getContext('2d'); x.setTransform(S, 0, 0, S, 0, 0); x.fillStyle = '#10141c'; x.fillRect(0, 0, W, H);
  for (let y = 0; y < DESK; y += 24) { x.fillStyle = y % 48 ? '#121722' : '#111520'; x.fillRect(0, y, W, 24); }
  x.fillStyle = '#0a0c12'; x.fillRect(40, 70, 190, 170); x.fillStyle = '#0d1a33'; x.fillRect(48, 78, 174, 154);
  for (let i = 0; i < 26; i++) { x.fillStyle = i % 5 ? '#3b4a6b' : '#f6f7f5'; x.fillRect(52 + ((i * 37) % 168), 82 + ((i * 53) % 90), 2, 2); }
  x.fillStyle = '#e8eef9'; x.fillRect(186, 92, 18, 18); x.fillStyle = '#0d1a33'; x.fillRect(180, 88, 12, 14);
  for (const r of [[50, 180, 26, 52], [78, 160, 30, 72], [110, 190, 20, 42], [132, 150, 34, 82], [168, 176, 22, 56], [192, 166, 28, 66]]) {
    x.fillStyle = '#0b1220'; x.fillRect(...r);
    for (let j = r[1] + 6; j < 232; j += 10) for (let i = r[0] + 4; i < r[0] + r[2] - 4; i += 8) if ((i * j) % 7 < 3) { x.fillStyle = (i + j) % 3 ? '#ffe900' : '#00eadb'; x.globalAlpha = .6; x.fillRect(i, j, 3, 4); x.globalAlpha = 1; }
  }
  x.fillStyle = '#232a37'; x.fillRect(132, 70, 6, 170); x.fillRect(40, 152, 190, 5); x.fillStyle = '#2b3035'; x.fillRect(32, 240, 206, 10);
  x.fillStyle = '#1a2030'; x.fillRect(290, 80, 150, 110); x.fillStyle = '#0c0d0f'; x.fillRect(296, 86, 138, 98);
  ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff', '#ff49cf'].forEach((c, i) => { x.fillStyle = c; x.fillRect(306 + i * 17, 150, 15, 6); });
  x.fillStyle = '#f6f7f5'; x.font = '700 20px "Pixelify Sans"'; x.fillText('ARCADE', 326, 128);
  x.fillStyle = '#2b3035'; x.fillRect(270, 262, 190, 8); x.fillStyle = '#3a3f48'; x.fillRect(282, 236, 16, 26); x.fillRect(302, 244, 14, 18); x.fillStyle = '#2f7dff'; x.fillRect(320, 240, 10, 22); x.fillStyle = '#ff453a'; x.fillRect(334, 246, 22, 16);
  const lg = x.createRadialGradient(250, DESK, 10, 250, DESK, 320); lg.addColorStop(0, 'rgba(255,233,0,.10)'); lg.addColorStop(1, 'rgba(255,233,0,0)'); x.fillStyle = lg; x.fillRect(0, 120, W, DESK - 120);
  x.fillStyle = '#8b5a2b'; x.fillRect(0, DESK, W, 8); x.fillStyle = '#7a4a22'; x.fillRect(0, DESK + 8, W, LANE - DESK + 6); x.fillStyle = '#a06a35'; x.fillRect(0, DESK, W, 2);
  x.fillStyle = '#5a3416'; x.fillRect(0, LANE + 14, W, 40); x.fillStyle = '#4a2a12'; for (let i = 0; i < W; i += 60) x.fillRect(i, LANE + 16, 2, 36);
  x.fillStyle = '#0b0d12'; x.fillRect(0, LANE + 54, W, H - LANE - 54); x.fillStyle = '#141823'; for (let i = 0; i < W; i += 48) x.fillRect(i, FLOOR + 6, 40, 2);
  x.fillStyle = 'rgba(0,0,0,.45)'; x.fillRect(0, LANE + 54, W, 10);
}
paintBg();

function drawCat(t) {
  const c = catObj(), a = G ? G.cat : null;
  if (c.kind === 'token') {
    // the holder's own cat: one still frame, moved by code (breathe, lunge, hop, shake)
    const sp = c.sprite; let dx = 0, dy = 0, rot = 0, sy = 1 + (Math.floor(t * 2) % 2 ? .015 : 0);
    if (a && a.anim !== 'idle') {
      const k = a.at;
      if (a.anim === 'jump') { if (k > .22) a.anim = 'idle'; rot = -.12 * Math.sin(Math.min(1, k / .22) * Math.PI); }
      else if (a.anim === 'fail') { if (k > .6) a.anim = 'idle'; dx = Math.round(Math.sin(k * 60) * 4 * (1 - k / .6)); }
      else if (a.anim === 'happy') { if (k > .5) a.anim = 'idle'; dy = -Math.round(Math.sin(Math.min(1, k / .5) * Math.PI) * 14); }
    }
    if (state === 'over') { rot = .05; }
    const lx = a ? -18 * Math.sin(Math.min(1, a.lunge) * Math.PI) : 0;
    ctx.save(); ctx.translate(Math.round((CATX + lx + dx) * S), Math.round((DESK + 4 + dy) * S)); ctx.rotate(rot); ctx.scale(1, sy);
    ctx.imageSmoothingEnabled = true; ctx.drawImage(sp, -sp.width / 2, -sp.height); ctx.imageSmoothingEnabled = false; ctx.restore();
    return;
  }
  if (!c.img.complete) return;
  let row = ROW.idle, col = Math.floor(t * 6) % NF.idle;
  if (a && a.anim !== 'idle') { const n = a.anim === 'happy' ? c.happyN : NF[a.anim], fps = a.anim === 'jump' ? 22 : 12; col = Math.floor(a.at * fps); if (col >= n) { a.anim = 'idle'; col = Math.floor(t * 6) % NF.idle; } else row = ROW[a.anim]; }
  if (a && a.anim === 'idle' && state === 'play' && SIM) {
    let tgt = null; for (const o of SIM.items) if (o.x > ZONE_X - 230 && o.x < ARRIVE) { if (!tgt || o.x > tgt.x) tgt = o; }
    if (tgt) { const hx = CATX, hy = DESK - c.foot + CH * .42, dx = tgt.x + tgt.w / 2 - hx, dy = LANE - IMG[tgt.k].h / 2 - hy; const d = Math.round(((Math.atan2(dx, -dy) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 8)) % 16; row = d < 8 ? ROW.lookA : ROW.lookB; col = d % 8; }
  }
  if (state === 'over') { row = ROW.fail; col = 4 + Math.floor(t * 3) % 3; }
  const lx = a ? -18 * Math.sin(Math.min(1, a.lunge) * Math.PI) : 0;
  ctx.drawImage(c.img, col * CW, row * CH, CW, CH, Math.round((CATX - CW / 2 + lx) * S), Math.round((DESK + 2 - c.foot) * S), CW * S, CH * S);
}
function drawItem(k, x, y, rot, sc, glow) {
  const im = IMG[k].img, w = im.width / S, h = im.height / S;
  ctx.save(); ctx.translate(Math.round((x + w / 2) * S), Math.round((y - h / 2) * S)); if (rot) ctx.rotate(rot); if (sc && sc !== 1) ctx.scale(sc, sc);
  if (glow) { ctx.globalAlpha = .35 + .25 * Math.sin(G.t * 10); ctx.fillStyle = '#ffe900'; ctx.fillRect(-im.width / 2 - 6, -im.height / 2 - 6, im.width + 12, im.height + 12); ctx.globalAlpha = 1; }
  ctx.drawImage(im, -im.width / 2, -im.height / 2); ctx.restore();
}
const px = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(Math.round(x * S), Math.round(y * S), Math.round(w * S), Math.round(h * S)); };
function text(s, x, y, size, col, align = 'left', font = '"Pixelify Sans"') { ctx.font = `700 ${size * S}px ${font}`; ctx.textAlign = align; ctx.lineJoin = 'round'; ctx.lineWidth = 5 * S; ctx.strokeStyle = '#0c0d0f'; ctx.strokeText(s, x * S, y * S); ctx.fillStyle = col; ctx.fillText(s, x * S, y * S); }
function heart(x, y, on) { const m = ['.KK.KK.', 'KRRKRRK', 'KRRRRRK', '.KRRRK.', '..KRK..', '...K...']; for (let j = 0; j < m.length; j++) for (let i = 0; i < 7; i++) { const k = m[j][i]; if (k !== '.') px(x + i * 2, y + j * 2, 2, 2, k === 'K' ? '#0c0d0f' : (on ? '#ff453a' : '#2b3035')); } }

function effects(dt) {
  const g = G; g.t += dt; g.cat.at += dt; g.cat.lunge = Math.max(0, g.cat.lunge - dt * 6); g.shake = Math.max(0, g.shake - dt * 40); g.flash = Math.max(0, g.flash - dt);
  for (const o of g.flying) {
    o.vy += 1100 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.rot += o.vr * dt; o.sc = Math.min(1.35, o.sc + dt * .5);
    if (o.y > FLOOR && o.vy > 0) {
      o.dead = true;
      if (o.k !== 'ticket') { sfx('crash'); g.shake = Math.max(g.shake, 5); pop(o.x + 20, FLOOR - 30, ['CRASH', 'SMASH', 'CLONK', 'BYE'][Math.floor(Math.random() * 4)], '#f6f7f5', 18); }
      const cols = IMG[o.k].colors;
      for (let i = 0; i < 14; i++) g.parts.push({ x: o.x + 25, y: FLOOR - 4, vx: (Math.random() - .5) * 260, vy: -60 - Math.random() * 220, s: 3 + Math.floor(Math.random() * 3), c: cols[i % cols.length], life: 2, settle: true });
    }
  }
  g.flying = g.flying.filter((o) => !o.dead);
  for (const p of g.parts) {
    p.vy += 900 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt;
    if (p.settle && p.y >= FLOOR + 8 + Math.random() * 16 && p.vy > 0) { p.life = 0; if (g.debris.length < 260 && p.x > 0 && p.x < W) g.debris.push({ x: p.x, y: Math.min(H - 6, p.y), s: p.s, c: p.c }); }
  }
  g.parts = g.parts.filter((p) => p.life > 0 && p.y < H + 20);
  for (const p of g.pops) p.t += dt; g.pops = g.pops.filter((p) => p.t < .9);
}

let last = performance.now(), clock = 0;
function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now; clock += dt;
  if (state === 'play' && SIM && !SIM.over) {
    acc += dt;
    while (acc >= TICK && !SIM.over) {
      acc -= TICK;
      const t = pendingTap; pendingTap = false;
      G.lastCombo = SIM.combo;
      SIM.step(t);
      if (t) G.taps.push(SIM.tick);
    }
  }
  if (G) effects(dt);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const sh = G ? G.shake : 0; ctx.setTransform(1, 0, 0, 1, (Math.random() - .5) * sh * S, (Math.random() - .5) * sh * S);
  ctx.drawImage(bg, 0, 0);
  const zc = ZONE_X + ZONE_W / 2, hot = SIM && state === 'play' && SIM.items.some((o) => Math.abs(o.x + o.w / 2 - zc) <= ZONE_W / 2 + o.w / 2);
  ctx.globalAlpha = hot ? .9 : .45; ctx.setLineDash([4 * S, 4 * S]); ctx.lineWidth = 2 * S; ctx.strokeStyle = hot ? '#ffe900' : '#a1a6ad'; ctx.strokeRect(ZONE_X * S, (DESK + 4) * S, ZONE_W * S, (LANE - DESK + 8) * S); ctx.setLineDash([]); ctx.globalAlpha = 1;
  if (state !== 'play' || (SIM && SIM.knocked < 3)) text('PAW ZONE', zc, DESK + 38, 11, '#a1a6ad', 'center', 'Silkscreen');
  if (G) for (const d of G.debris) px(d.x, d.y, d.s, d.s, d.c);
  drawCat(clock);
  if (G) {
    if (SIM && state === 'play') for (const o of SIM.items) drawItem(o.k, o.x, LANE, 0, 1, o.k === 'ticket');
    for (const o of G.flying) drawItem(o.k, o.x, o.y, o.rot, o.sc);
    for (const p of G.parts) px(p.x, p.y, p.s, p.s, p.c);
    if (G.cat.lunge > 0) { ctx.globalAlpha = Math.min(1, G.cat.lunge * 1.4); ctx.strokeStyle = '#f6f7f5'; ctx.lineWidth = 4 * S; ctx.beginPath(); ctx.arc((zc + 10) * S, (LANE - 26) * S, 34 * S, Math.PI * .85, Math.PI * 1.45); ctx.stroke(); ctx.globalAlpha = 1; }
    for (const p of G.pops) { ctx.globalAlpha = Math.max(0, 1 - p.t / .9); text(p.txt, p.x, p.y - p.t * 40, p.size, p.col, 'center'); ctx.globalAlpha = 1; }
    if (G.flash > 0) { ctx.fillStyle = `rgba(255,69,58,${G.flash})`; ctx.fillRect(0, 0, W * S, H * S); }
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (SIM && state !== 'menu') {
    px(0, 0, W, 58, 'rgba(12,13,15,.72)'); const sc = SIM.score.toLocaleString('en-US'); text(sc, 16, 40, 26, '#ffe900', 'left', 'Silkscreen');
    if (SIM.mult > 1) text('x' + SIM.mult, 16 + sc.length * 21 + 12, 40, 22, '#00eadb');
    for (let i = 0; i < 9; i++) heart(W - 16 - (9 - i) * 17, 14, i < SIM.lives);
    if (SIM.combo > 1) text(`COMBO ${SIM.combo}`, W - 16, 52, 12, '#a1a6ad', 'right', 'Silkscreen');
    if (G.run) text('RANKED', W / 2, 26, 11, '#00eadb', 'center', 'Silkscreen');
  }
  requestAnimationFrame(frame);
}

Promise.all([document.fonts.load('700 20px "Pixelify Sans"'), document.fonts.load('20px Silkscreen'), document.fonts.load('500 20px "Space Grotesk"')]).catch(() => {}).finally(paintBg);
requestAnimationFrame(frame);
renderStatus(); renderPicks(); loadBoard();
if (CFG.demo) $('wallet').addEventListener('demo-reveal', async () => { if (ME) setMe({ ...ME, revealed: DEMO.revealed }); else if (DEMO.revealed) wmsg('Connect the preview wallet to see your own cats in the game.'); });
if (!CFG.demo) api('me').then(setMe, () => { /* not signed in */ });
}
