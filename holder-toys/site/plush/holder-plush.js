// Holders: plushify your own revealed Weird Cat and take the felt plush home.
// Classic script loaded after the page script, so it shares its globals (cats, tiles, picks, commit,
// select, loadStrip, drawPortrait, previewCat, endPreview, glitch, NEUTRAL, CROP, TINTS, $).
// Sign-in is the Makers one (/make/api/makers.php). ?demo=1 = fake wallet + holder-demo/ files.
(() => {
  const DEMO = new URLSearchParams(location.search).has('demo');
  const DEMO_IDS = [45, 94, 152, 303, 333, 89];
  const API = '/make/api/makers.php';
  const g = (id) => document.getElementById(id);
  const short = (a) => a.slice(0, 6) + '…' + a.slice(-4);
  const hexUtf8 = (t) => '0x' + Array.from(new TextEncoder().encode(t), (b) => b.toString(16).padStart(2, '0')).join('');
  // loadStrip() prefixes "machine/", mount() appends "/meta.json": both paths are relative to /plush/
  const files = (id) => DEMO ? {
    strip: `../holder-demo/strip/${id}.webp`, rig: `holder-demo/rig/${id}`, plush: `holder-demo/plush/${id}.png`,
    plushpet: `holder-demo/plushpet/${id}.zip`, pet: `holder-demo/pet/${id}.zip`, art: `holder-demo/art/${id}.png` } : {
    strip: `../..${API}?a=h&k=strip&id=${id}`, rig: `../make/api/rig/${id}`, plush: `${API}?a=h&k=plush&id=${id}`,
    plushpet: `${API}?a=h&k=plushpet&id=${id}`, pet: `${API}?a=h&k=pet&id=${id}`, art: `${API}?a=art&id=${id}` };

  const css = document.createElement('style');
  css.textContent = `
  .menu-btn.holder-btn,.menu-btn.holder-btn *{color:#ffe900 !important;font-weight:700}
  #holderDlg .h-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:10px;margin:12px 0}
  #holderDlg .h-cat{background:#111316;border:2px solid #2b3035;padding:6px;color:#fff;font:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:4px}
  #holderDlg .h-cat img{width:72px;height:72px;object-fit:contain}
  #holderDlg .h-cat[aria-pressed="true"]{border-color:#64ff00}
  #holderDlg .h-row{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
  #holderDlg .h-row a,#holderDlg .h-row button,#holderDlg .h-go{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;background:#fff;color:#000;text-decoration:none;font:inherit;font-weight:700;border:0;cursor:pointer}
  #holderDlg [hidden]{display:none !important}
  #holderDlg .h-msg.bad{color:#ff8b8b}#holderDlg .h-msg.ok{color:#a6ff2e}
  #holderDlg code{background:#000;padding:2px 6px;overflow-wrap:anywhere}
  .pick.is-nft .nm::after{content:" ★";color:#ffe900}`;
  document.head.append(css);

  const btn = document.createElement('button');
  btn.className = 'menu-btn holder-btn'; btn.type = 'button'; btn.id = 'holderBtn'; btn.textContent = 'my cats';
  btn.title = 'Holders: plushify your own Weird Cat';
  g('installBtn').before(btn);

  const dlg = document.createElement('dialog');
  dlg.className = 'menu'; dlg.id = 'holderDlg'; dlg.setAttribute('aria-labelledby', 'hTitle');
  dlg.innerHTML = `<div class="m-frame"><div class="m-ring"><div class="m-core">
    <div class="m-bar"><h2 id="hTitle">Your Weird Cats</h2><button class="m-x" id="hClose" type="button" aria-label="Close">X</button></div>
    <div id="hGate"><p class="m-lead">Holders only. Sign in with the wallet that holds your revealed Weird Cat: it joins the roster, you plushify it in the machine and take the felt plush home. Signing is free: no transaction, no gas.</p>
      <button class="h-go" id="hConnect" type="button">connect wallet</button><p class="m-lead h-msg" id="hMsg" aria-live="polite"></p></div>
    <div id="hCats" hidden><p class="m-lead" id="hWho"></p><div class="h-grid" id="hGrid"></div>
      <div id="hPick" hidden><p class="m-lead"><b id="hName"></b></p>
        <div class="h-row"><button type="button" id="hPlushify">put it in the machine</button>
          <a id="hPng" download>plush image (PNG)</a><a id="hPlushPet" download>plush pet (.zip)</a><a id="hPet" download>pixel Codex Pet (.zip)</a></div>
        <p class="m-lead h-msg ok" id="hSewing" hidden>This plush is still being sewn. Come back later today. The pixel Codex Pet is ready now.</p>
        <p class="m-lead">Install a pet: unzip it into <code id="hPath">~/.codex/pets/</code> (Windows <code>%USERPROFILE%\\.codex\\pets\\</code>), then Codex → Settings → Pets → Refresh.</p></div></div>
  </div></div></div>`;
  document.body.append(dlg);

  const msg = (t, cls = '') => { const m = g('hMsg'); m.textContent = t; m.className = 'm-lead h-msg ' + cls; };
  const api = async (a, body) => {
    const r = await fetch(`${API}?a=${a}`, body ? { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : { credentials: 'same-origin' });
    let j = {}; try { j = await r.json(); } catch (e) { /* ignore */ }
    if (!r.ok) throw new Error(j.error || `error ${r.status}`);
    return j;
  };

  let mine = [], picked = null, added = false, plushReady = new Set();
  // plushes are still being sewn for some cats: a cat joins the machine only once its rig exists
  const checkReady = (ids) => Promise.all(ids.map((id) => fetch(`${DEMO ? '' : '/plush/'}${files(id).rig}/meta.json`, { credentials: 'same-origin' })
    .then((r) => r.ok && plushReady.add(id), () => {})));
  const catOf = (id) => cats.find((c) => c.nft === id);
  function addToRoster(ids) {                       // holder tiles go first in the roster, marked with a star
    if (added) return; added = true;
    const grid = $('grid');
    const fresh = ids.filter((id) => plushReady.has(id)).map((id) => { const f = files(id); return { key: `nft${id}`, name: `#${id}`, strip: f.strip, dots: f.rig, nft: id }; });
    cats.unshift(...fresh);
    $('total').textContent = String(cats.length).padStart(2, '0');
    fresh.slice().reverse().forEach((c) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'pick is-nft'; b.dataset.key = c.key;
      b.style.setProperty('--tint', TINTS[c.nft % TINTS.length]);
      b.setAttribute('aria-label', `Weird Cat ${c.name}, your cat`);
      const cv = document.createElement('canvas'); cv.width = CROP[2]; cv.height = CROP[3]; b.append(cv);
      b.append(Object.assign(document.createElement('span'), { className: 'nm', textContent: c.name }));
      b.insertAdjacentHTML('beforeend', '<span class="cursor"></span><span class="flashp"></span>');
      loadStrip(c).then((im) => drawPortrait(cv.getContext('2d'), im, NEUTRAL));
      b.onclick = () => commit(c);
      b.addEventListener('pointerenter', () => { glitch(cv); previewCat(c); });
      picks.unshift({ cat: c, canvas: cv, frame: NEUTRAL });
      tiles.unshift(b); grid.prepend(b);
    });
    // more roster rows change the page layout: let the page re-place the plush world (it listens to resize)
    requestAnimationFrame(() => dispatchEvent(new Event('resize')));
  }
  async function showCats(address, ids) {
    await checkReady(ids);
    mine = ids; addToRoster(ids);
    g('hGate').hidden = true; g('hCats').hidden = false;
    g('hWho').textContent = `${address ? short(address) : 'Preview wallet'} · ${ids.length} Weird Cat${ids.length === 1 ? '' : 's'}. ${plushReady.size ? 'Plushes are in the roster now, marked with a star.' : ''}`;
    g('hGrid').innerHTML = ids.map((id) => `<button type="button" class="h-cat" data-id="${id}" aria-pressed="false"><img alt="" loading="lazy" src="${plushReady.has(id) ? files(id).plush : files(id).art}"><span>#${id}</span></button>`).join('');
    if (ids.length) pickCat(ids[0]);
  }
  function pickCat(id) {
    picked = id; const f = files(id);
    for (const b of g('hGrid').children) b.setAttribute('aria-pressed', String(+b.dataset.id === id));
    g('hPick').hidden = false; g('hName').textContent = `Weird Cat #${id}`;
    g('hPng').href = f.plush; g('hPng').download = `weird-cat-${id}-plush.png`;
    g('hPlushPet').href = f.plushpet; g('hPlushPet').download = `weird-cats-plush-nft-${id}.zip`;
    g('hPet').href = f.pet; g('hPet').download = `weird-cats-nft-${id}.zip`;
    g('hPath').textContent = `~/.codex/pets/weird-cats-plush-nft-${id}/`;
    const ok = plushReady.has(id);
    for (const k of ['hPlushify', 'hPng', 'hPlushPet']) g(k).hidden = !ok;
    g('hSewing').hidden = ok;
    if (!ok) g('hPath').textContent = `~/.codex/pets/weird-cats-nft-${id}/`;
  }
  g('hGrid').addEventListener('click', (e) => { const b = e.target.closest('[data-id]'); if (b) pickCat(+b.dataset.id); });
  g('hPlushify').addEventListener('click', () => {
    const c = catOf(picked); if (!c) return;
    dlg.close(); commit(c);
    setTimeout(() => { if (current === c && typeof plushify === 'function') plushify(); }, 700);
  });
  g('hConnect').addEventListener('click', async () => {
    if (DEMO) { showCats(null, DEMO_IDS); return; }
    const eth = window.ethereum;
    if (!eth) { msg(/Android|iPhone|iPad/i.test(navigator.userAgent) ? 'Open this page inside your wallet app’s browser (MetaMask, Rabby, Coinbase Wallet) to connect.' : 'No wallet found. Install MetaMask or Rabby, then reload.', 'bad'); return; }
    let addr;
    try { [addr] = await eth.request({ method: 'eth_requestAccounts' }); } catch (e) { msg('Connection cancelled.', 'bad'); return; }
    if (!addr) return;
    try {
      const { message } = await api('nonce');
      msg('Sign the message in your wallet. It is free: no transaction, no gas.');
      let signature;
      try { signature = await eth.request({ method: 'personal_sign', params: [hexUtf8(message), addr] }); } catch (e) { msg('Signature cancelled.', 'bad'); return; }
      msg('Checking your cats on Robinhood Chain…');
      const j = await api('login', { address: addr, message, signature });
      if (j.tokens && j.tokens.length) showCats(j.address, j.tokens);
      else msg(`No Weird Cat in ${short(j.address)}. Try the wallet that holds it, or grab one on OpenSea.`, 'bad');
    } catch (e) { msg(e.message && !/^error \d/.test(e.message) ? e.message : 'Could not reach the server right now. Try again in a minute.', 'bad'); }
  });
  g('hClose').onclick = () => dlg.close();
  btn.onclick = () => { dlg.showModal(); g('hClose').focus(); };
  // already signed in on the site (Makers, District): bring the cats straight into the roster
  const ready = () => tiles.length ? (!DEMO && api('me').then((j) => j.tokens && j.tokens.length && showCats(j.address, j.tokens), () => {})) : setTimeout(ready, 300);
  ready();
})();
