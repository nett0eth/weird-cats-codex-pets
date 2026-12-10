/* REVEAL HOME (12/10): wall of revealed cats that follow the cursor + Find your cat. Same head rules as the token viewer. */
(() => {
  const root = document.getElementById('rv'); if (!root) return;
  const ART = root.dataset.art || '/reveal/', WALL = root.dataset.wall;
  // [token, background, head x, head y] for each row of wall.webp (9 frames per row)
  const CATS = [[57,"#b3fa03",0.4994,0.5687],[91,"#026340",0.4994,0.5687],[94,"#2d67ad",0.4994,0.5387],[100,"#a85044",0.4994,0.5687],[104,"#b3fbe5",0.4994,0.5687],[112,"#2f4872",0.4994,0.3787],[120,"#b3fa03",0.4994,0.5687],[123,"#d0b564",0.4994,0.5687],[153,"#2d67ad",0.4994,0.4188],[167,"#2d67ad",0.5094,0.4288],[170,"#2f4872",0.5344,0.3588],[178,"#d0b564",0.4994,0.3488],[191,"#2d67ad",0.4994,0.5687],[198,"#2d67ad",0.4994,0.5687],[215,"#b3fbe5",0.4994,0.3787],[248,"#d0b564",0.4994,0.4188],[260,"#b3fa03",0.4994,0.5687],[300,"#000101",0.4994,0.5687],[308,"#2f4872",0.4994,0.5687],[334,"#2f4872",0.4994,0.5687],[364,"#2d67ad",0.4994,0.5387],[373,"#b3fbe5",0.4994,0.5687],[374,"#2d67ad",0.4994,0.3887],[403,"#2f4872",0.4994,0.5687],[410,"#026340",0.4994,0.3787],[468,"#b3fbe5",0.4994,0.5687],[475,"#b3fbe5",0.4994,0.5687],[497,"#b3fa03",0.5094,0.4288],[501,"#2f4872",0.5194,0.4288],[517,"#2d67ad",0.4994,0.5687],[543,"#b3fbe5",0.4994,0.5687],[597,"#b3fbe5",0.5194,0.4288],[611,"#000101",0.4994,0.5687],[625,"#b3fa03",0.6494,0.3287],[631,"#566744",0.4994,0.5687],[636,"#2f4872",0.4994,0.4387],[639,"#2d67ad",0.4994,0.5687],[650,"#b3fbe5",0.4994,0.5687],[677,"#b3fa03",0.5194,0.4288],[687,"#2f4872",0.4994,0.5687],[689,"#2f4872",0.4994,0.5387],[702,"#2f4872",0.4994,0.5687],[704,"#d0b564",0.4994,0.3488],[722,"#026340",0.4994,0.5687],[731,"#a85044",0.5594,0.4288],[742,"#026340",0.4994,0.5687],[786,"#d0b564",0.4994,0.5188],[792,"#b3fbe5",0.5194,0.4288],[806,"#a85044",0.5194,0.4288],[808,"#d0b564",0.4994,0.5687],[810,"#a85044",0.4994,0.5687],[813,"#d0b564",0.4994,0.5387],[862,"#2f4872",0.4994,0.5687],[872,"#b3fa03",0.4994,0.5687],[970,"#d0b564",0.4994,0.3887],[983,"#b3fbe5",0.5094,0.3688]];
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
    } catch (e) { if (my === seq) msg.textContent = 'No cat with that number. Try another one.'; }
  };
  form.addEventListener('submit', e => { e.preventDefault(); const n = parseInt(inp.value, 10); if (n > 0) show(n); else msg.textContent = 'Type a token number.'; });
  inp.addEventListener('input', () => { inp.value = inp.value.replace(/\D/g, ''); });
  // start with a random cat from the wall, so the block is never empty
  show(CATS[Math.floor(Math.random() * N)][0], true);
})();
