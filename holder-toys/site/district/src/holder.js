// Holders: walk your own revealed Weird Cat in the District and download it as a Codex Pet.
// Same wallet sign-in as the Makers (/make/api/makers.php, cookie session shared site-wide).
// Files are served only for tokens the signed-in wallet holds (?a=h&k=...).
// ?demo=1 uses holder-demo/ files and a fake wallet (preview only).
import { ATLAS_SCALE, auraColor, neutralThumb } from './sprites.js';

const DEMO = new URLSearchParams(location.search).has('demo');
const DEMO_IDS = [45, 94, 152, 303, 333, 89];
const API = '/make/api/makers.php';
const $ = (id) => document.getElementById(id);
const url = (k, id) => (DEMO ? `holder-demo/${k}/${id}.${{ atlas: 'webp', pet: 'zip', art: 'png' }[k]}` : k === 'art' ? `${API}?a=art&id=${id}` : `${API}?a=h&k=${k}&id=${id}`);
const short = (a) => a.slice(0, 6) + '…' + a.slice(-4);
const hexUtf8 = (t) => '0x' + Array.from(new TextEncoder().encode(t), (b) => b.toString(16).padStart(2, '0')).join('');

const panel = document.createElement('section');
panel.className = 'install-panel holder-panel pixel-panel neon';
panel.id = 'holder'; panel.hidden = true;
panel.setAttribute('aria-labelledby', 'holder-title');
panel.innerHTML = `
  <header><div><p class="eyebrow">Holders only</p><h2 id="holder-title">Bring your Weird Cat</h2></div>
  <button class="close" id="close-holder" type="button" aria-label="Close">×</button></header>
  <div id="holder-gate">
    <p class="note">Hold a revealed Weird Cat? Sign in with your wallet and walk the District as your own cat, then take it home as a Codex Pet. Signing is free: no transaction, no gas.</p>
    <button type="button" id="holder-connect" class="holder-cta">Connect wallet</button>
    <p class="note holder-msg" id="holder-msg" aria-live="polite"></p>
  </div>
  <div id="holder-cats" hidden>
    <p class="note" id="holder-who"></p>
    <div class="holder-grid" id="holder-grid" role="group" aria-label="Your Weird Cats"></div>
    <div class="holder-pick" id="holder-pick" hidden>
      <h3 id="holder-pick-name"></h3>
      <div class="holder-actions">
        <button type="button" id="holder-walk" class="holder-cta">Walk as this cat</button>
        <a id="holder-zip" class="holder-cta" download>Download Codex Pet</a>
      </div>
      <ol class="steps holder-steps">
        <li><span class="step-num">1</span><div><h3>Unzip it into your pets folder</h3><div class="snippet"><code id="holder-path">~/.codex/pets/weird-cats-nft-1/</code><button type="button" data-copy="holder-path">Copy</button></div><p class="note">Windows: <code>%USERPROFILE%\\.codex\\pets\\</code></p></div></li>
        <li><span class="step-num">2</span><div><h3>Switch it on</h3><p class="note">Codex → Settings → Pets → Refresh, then choose your cat.</p></div></li>
      </ol>
    </div>
  </div>`;
document.querySelector('#install')?.after(panel);

const style = document.createElement('style');
style.textContent = `
.holder-panel{max-height:min(86vh,720px);overflow:auto}
.holder-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(64px,1fr));gap:8px;margin:8px 0 12px}
.holder-grid button{padding:0;aspect-ratio:1;display:grid;place-items:center;position:relative;overflow:hidden}
.holder-grid img{width:100%;height:100%;object-fit:cover;image-rendering:pixelated}
.holder-grid b{position:absolute;left:3px;bottom:2px;font-size:11px;color:#fff;text-shadow:0 1px 0 #000,1px 0 0 #000}
.holder-grid button[aria-pressed="true"]{outline:2px solid #8ffcff;outline-offset:1px}
.holder-actions{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 4px}
.holder-cta{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;text-decoration:none}
a.holder-cta{background:var(--fill-active,#8ffcff);color:#0b0d14;font-weight:600}
.holder-msg.bad{color:#ff8b8b}.holder-msg.ok{color:#a6ff2e}
#open-holder{font-weight:600}`;
document.head.append(style);

const btn = document.createElement('button');
btn.type = 'button'; btn.id = 'open-holder'; btn.textContent = 'Your cat';
btn.title = 'Holders: walk as your own Weird Cat';
$('open-install')?.before(btn);

const msg = (t, cls = '') => { const m = $('holder-msg'); m.textContent = t; m.className = 'note holder-msg ' + cls; };
const api = async (a, body) => {
  const r = await fetch(`${API}?a=${a}`, body ? { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : { credentials: 'same-origin' });
  let j = {}; try { j = await r.json(); } catch { /* ignore */ }
  if (!r.ok) throw new Error(j.error || `error ${r.status}`);
  return j;
};

let picked = null;
function showCats(address, tokens) {
  $('holder-gate').hidden = true; $('holder-cats').hidden = false;
  $('holder-who').textContent = `${address ? short(address) : 'Preview wallet'} · ${tokens.length} Weird Cat${tokens.length === 1 ? '' : 's'}. Pick one.`;
  $('holder-grid').innerHTML = tokens.map((id) => `<button type="button" data-id="${id}" aria-pressed="false" aria-label="Weird Cat #${id}"><img alt="" loading="lazy" src="${url('art', id)}"><b>#${id}</b></button>`).join('');
  if (tokens.length) pick(tokens[0]);
}
function pick(id) {
  picked = id;
  for (const b of $('holder-grid').children) b.setAttribute('aria-pressed', String(+b.dataset.id === id));
  $('holder-pick').hidden = false;
  $('holder-pick-name').textContent = `Weird Cat #${id}`;
  $('holder-zip').href = url('pet', id);
  $('holder-zip').setAttribute('download', `weird-cats-nft-${id}.zip`);
  $('holder-path').textContent = `~/.codex/pets/weird-cats-nft-${id}/`;
}
$('holder-grid').addEventListener('click', (e) => { const b = e.target.closest('button[data-id]'); if (b) pick(+b.dataset.id); });

const loadImage = (src) => new Promise((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => bad(new Error('load ' + src)); i.src = src; });
const nftCats = new Map();
async function walkAs(id) {
  const D = window.district; if (!D) return;
  let cat = nftCats.get(id);
  if (!cat) {
    let image = await loadImage(url('atlas', id));
    if (ATLAS_SCALE !== 1) {                         // phones use half atlases: same source rects × 0.5
      const c = document.createElement('canvas'); c.width = image.width * ATLAS_SCALE; c.height = image.height * ATLAS_SCALE;
      const x = c.getContext('2d'); x.imageSmoothingEnabled = false; x.drawImage(image, 0, 0, c.width, c.height); image = c;
    }
    const e = D.explorer;
    cat = {
      data: { slug: `nft-${id}`, name: `#${id}`, number: id, asset: '' },
      image, aura: auraColor(image), thumb: neutralThumb(image),
      home: { x: e.x, y: e.y, front: false, wander: null, state: null },   // the cat you were takes this spot
      x: e.x, y: e.y, district: null, state: null, oneShot: null, nextFidget: 3, noticed: false, walk: null, vx: 0, vy: 0, hop: 0,
    };
    nftCats.set(id, cat);
  }
  panel.hidden = true;
  D.playAs(cat);
  // the cat you were walks back to its home, which is often right where you stand: take one step aside
  setTimeout(() => { const ex = D.explorer; if (ex.cat === cat) { ex.x += 44; ex.y += 10; } }, 650);
}
$('holder-walk').addEventListener('click', () => picked && walkAs(picked).catch(() => msg('Could not load your cat. Try again.', 'bad')));

$('holder-connect').addEventListener('click', async () => {
  if (DEMO) { showCats(null, DEMO_IDS); return; }
  const eth = window.ethereum;
  if (!eth) { msg(/Android|iPhone|iPad/i.test(navigator.userAgent) ? 'Open this page inside your wallet app’s browser (MetaMask, Rabby, Coinbase Wallet) to connect.' : 'No wallet found. Install MetaMask or Rabby, then reload.', 'bad'); return; }
  let addr;
  try { [addr] = await eth.request({ method: 'eth_requestAccounts' }); } catch { msg('Connection cancelled.', 'bad'); return; }
  if (!addr) return;
  try {
    const { message } = await api('nonce');
    msg('Sign the message in your wallet. It is free: no transaction, no gas.');
    let signature;
    try { signature = await eth.request({ method: 'personal_sign', params: [hexUtf8(message), addr] }); } catch { msg('Signature cancelled.', 'bad'); return; }
    msg('Checking your cats on Robinhood Chain…');
    const j = await api('login', { address: addr, message, signature });
    if (j.tokens?.length) showCats(j.address, j.tokens);
    else msg(`No Weird Cat in ${short(j.address)}. Try the wallet that holds it, or grab one on OpenSea.`, 'bad');
  } catch (e) { msg(e.message && !/^error \d/.test(e.message) ? e.message : 'Could not reach the server right now. Try again in a minute.', 'bad'); }
});

panel.querySelectorAll('[data-copy]').forEach((b) => b.addEventListener('click', async () => {
  try { await navigator.clipboard.writeText($(b.dataset.copy).textContent); b.textContent = 'Copied'; } catch { b.textContent = 'Select it'; }
}));
$('close-holder').addEventListener('click', () => { panel.hidden = true; });
btn.addEventListener('click', () => {
  document.querySelector('#install').hidden = true;
  panel.hidden = !panel.hidden;
  if (!panel.hidden && !DEMO && $('holder-cats').hidden) api('me').then((j) => j.tokens?.length && showCats(j.address, j.tokens), () => {});
});
