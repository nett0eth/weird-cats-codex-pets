/* REVEAL HOME (12/10): wall of revealed cats that follow the cursor + Find your cat. Same head rules as the token viewer. */
(() => {
  const root = document.getElementById('rv'); if (!root) return;
  const ART = root.dataset.art || '/reveal/', WALL = root.dataset.wall;
  // [token, background, head x, head y] for each row of wall.webp (9 frames per row). Only minted ids (<= 363 on 12/10): the site 404s unminted tokens.
  const CATS = [[39,"#026340",0.6494,0.3287],[40,"#566744",0.4994,0.4188],[45,"#b3fa03",0.4994,0.3488],[58,"#2d67ad",0.4994,0.3887],[68,"#2f4872",0.5094,0.3688],[77,"#2f4872",0.4994,0.5687],[89,"#b3fbe5",0.4994,0.5687],[90,"#d0b564",0.4994,0.5687],[91,"#026340",0.4994,0.5687],[93,"#b3fbe5",0.5094,0.4288],[94,"#2d67ad",0.4994,0.5387],[96,"#b3fbe5",0.4994,0.5687],[97,"#2d67ad",0.4994,0.3787],[98,"#b3fbe5",0.4994,0.5687],[103,"#b3fbe5",0.4994,0.5687],[109,"#b3fa03",0.4994,0.3887],[111,"#b3fa03",0.4994,0.5387],[117,"#566744",0.5344,0.3588],[122,"#2f4872",0.4994,0.3887],[128,"#2f4872",0.4944,0.5387],[153,"#2d67ad",0.4994,0.4188],[160,"#2d67ad",0.4994,0.3787],[161,"#2f4872",0.4994,0.5687],[167,"#2d67ad",0.5094,0.4288],[177,"#026340",0.5094,0.3688],[178,"#d0b564",0.4994,0.3488],[179,"#2d67ad",0.4994,0.5687],[195,"#2f4872",0.4994,0.5687],[202,"#026340",0.4994,0.5387],[203,"#b3fbe5",0.4994,0.4188],[211,"#566744",0.6494,0.3287],[212,"#000101",0.4994,0.3488],[224,"#b3fbe5",0.4994,0.5687],[253,"#2d67ad",0.4994,0.3787],[258,"#026340",0.4994,0.5687],[266,"#2f4872",0.4994,0.3488],[268,"#2f4872",0.5394,0.4487],[270,"#2f4872",0.6494,0.3287],[271,"#566744",0.4994,0.5687],[277,"#2d67ad",0.4994,0.5687],[278,"#026340",0.4994,0.4188],[291,"#026340",0.4994,0.3488],[292,"#b3fbe5",0.4994,0.3887],[300,"#000101",0.4994,0.5687],[311,"#b3fa03",0.4994,0.5687],[312,"#566744",0.4994,0.5687],[313,"#b3fbe5",0.4994,0.5687],[321,"#566744",0.5344,0.3588],[326,"#a85044",0.4994,0.5687],[340,"#b3fa03",0.4994,0.5687],[353,"#026340",0.4994,0.5387],[355,"#2f4872",0.4994,0.5687],[357,"#b3fbe5",0.5194,0.4288],[360,"#566744",0.4994,0.5687],[362,"#000101",0.4994,0.5687],[363,"#d0b564",0.4994,0.4188]];
  const N = CATS.length;
  const atlasTile = (k, full) => { const c = CATS[k];
    return `<div class="rv-cat${full ? ' rv-full' : ''}" style="--cbg:${c[1]}"><div class="wc" data-hx="${c[2]}" data-hy="${c[3]}" style="background-image:url(${WALL});background-size:900% ${N * 100}%;--row:${(k / (N - 1) * 100).toFixed(4)}%"></div></div>`; };
  // wall: enough tiles for a big screen, neighbours differ (step 13, coprime with the row count)
  const grid = root.querySelector('.rv-grid');
  const fill = () => { const r = grid.getBoundingClientRect(), s = Math.max(96, Math.min(150, innerWidth * .11));
    const need = Math.ceil((r.width + 4) / s + 1) * Math.ceil((r.height + 4) / s + 1);
    if (grid.children.length >= need) return;
    let h = ''; for (let k = grid.children.length; k < need; k++) h += atlasTile((k * 13) % N); grid.insertAdjacentHTML('beforeend', h); };
  fill(); addEventListener('resize', fill);
  // makers block only when the switch is on (data-makers="on")
  const mkOn = root.dataset.makers === 'on', mk = root.querySelector('.rv-makers'), tag = root.querySelector('.rv-mk-tag');
  if (mkOn) { mk.hidden = false; mk.querySelectorAll('.rv-cat').forEach(el => { el.outerHTML = atlasTile(+el.dataset.k, true); }); if (tag) tag.textContent = 'Live'; }
  else if (tag) { tag.textContent = 'Next'; tag.classList.add('rv-next'); }

  // frame setter: atlas tiles use --row, single strips use 0
  const set = (el, f) => { if (el._f === f) return; el._f = f; el.style.backgroundPosition = `${f * 12.5}% var(--row, 0%)`; };
  const all = () => root.querySelectorAll('.wc');
  all().forEach(el => set(el, 0));
  let idle, raf, lx = -1, ly = -1;
  const look = (x, y) => {
    const H = innerHeight;
    all().forEach(el => {
      const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > H) return;
      if (el._f === undefined) set(el, 0);
      const cx = r.left + r.width * +el.dataset.hx, cy = r.top + r.height * +el.dataset.hy, dx = x - cx, dy = y - cy;
      if (Math.hypot(dx, dy) < Math.max(30, r.width * .09)) { set(el, 0); return; }
      const a = (Math.atan2(dx, -dy) * 180 / Math.PI + 360) % 360;
      if (el._f > 0) { const c = (el._f - 1) * 45; if (Math.abs(((a - c + 540) % 360) - 180) < 30) return; }
      set(el, 1 + Math.round(a / 45) % 8);
    });
    clearTimeout(idle); idle = setTimeout(() => all().forEach(el => set(el, 0)), 2600);
  };
  const go = (x, y) => { lx = x; ly = y; cancelAnimationFrame(raf); raf = requestAnimationFrame(() => look(x, y)); };
  addEventListener('pointermove', e => go(e.clientX, e.clientY), { passive: true });
  addEventListener('pointerdown', e => go(e.clientX, e.clientY), { passive: true });
  addEventListener('scroll', () => { if (lx >= 0) go(lx, ly); }, { passive: true });

  // Find your cat: metadata for the traits, the token's own html for its strip
  const form = root.querySelector('.rv-form'), inp = root.querySelector('.rv-inp'), msg = root.querySelector('.rv-msg'),
        dl = root.querySelector('.rv-dl'), links = root.querySelector('.rv-links'), big = root.querySelector('.rv-big');
  const SHOW = ['Fur', 'Aura', 'Background', 'Left Eye', 'Right Eye', 'Mouth', 'Head', 'Mouth Item'];
  const text = (tagName, t) => { const e = document.createElement(tagName); e.textContent = t; return e; };
  let seq = 0;
  const show = async (n, quiet) => {
    const my = ++seq; if (!quiet) msg.textContent = 'Looking for #' + n + '...';
    try {
      const [m, h] = await Promise.all([
        fetch(ART + 'metadata/' + n).then(r => { if (!r.ok) throw 0; return r.json(); }),
        fetch(ART + 'html/' + n + '.html').then(r => { if (!r.ok) throw 0; return r.text(); })]);
      if (my !== seq) return;
      const s = h.match(/data-strip="(data:image\/png;base64,[A-Za-z0-9+/=]+)"/), hx = h.match(/data-hx="([\d.]+)"/), hy = h.match(/data-hy="([\d.]+)"/);
      if (!s) throw 0;
      const bg = (m.attributes || []).find(a => a.trait_type === 'Background');
      big.style.setProperty('--cbg', '#0c0d0f');
      const img = new Image(); img.src = m.image || (ART + 'images/' + n + '.png');
      // background colour = the token PNG's corner pixel
      img.crossOrigin = 'anonymous';
      img.onload = () => { try { const c = document.createElement('canvas'); c.width = c.height = 1; const x = c.getContext('2d'); x.drawImage(img, 5, 5, 1, 1, 0, 0, 1, 1);
        const d = x.getImageData(0, 0, 1, 1).data; if (my === seq) big.style.setProperty('--cbg', `rgb(${d[0]},${d[1]},${d[2]})`); } catch (e) {} };
      big.innerHTML = '';
      const wc = document.createElement('div'); wc.className = 'wc';
      wc.dataset.hx = hx ? hx[1] : .5; wc.dataset.hy = hy ? hy[1] : .45;
      wc.style.backgroundImage = `url(${s[1]})`; wc.style.backgroundSize = '900% 100%'; big.append(wc); set(wc, 0);
      dl.textContent = ''; dl.append(text('dt', 'Token'), text('dd', '#' + n));
      const at = {}; (m.attributes || []).forEach(a => { at[a.trait_type] = a.value; });
      SHOW.forEach(k => { if (at[k] && at[k] !== 'None') dl.append(text('dt', k), text('dd', String(at[k]))); });
      links.textContent = '';
      const a2 = text('a', 'Full screen'); a2.href = ART + 'html/' + n + '.html'; a2.target = '_blank'; a2.rel = 'noopener';
      links.append(a2);
      if (!quiet) msg.textContent = (m.name || 'Weird Cat #' + n) + '. Move around it.';
    } catch (e) { if (my === seq) msg.textContent = "#" + n + " hasn't crossed yet. Only minted cats show up here."; }
  };
  form.addEventListener('submit', e => { e.preventDefault(); const n = parseInt(inp.value, 10); if (n > 0) show(n); else msg.textContent = 'Type a token number.'; });
  inp.addEventListener('input', () => { inp.value = inp.value.replace(/\D/g, ''); });
  // start with a random cat from the wall, so the block is never empty
  show(CATS[Math.floor(Math.random() * N)][0], true);
})();
