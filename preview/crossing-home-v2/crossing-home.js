// THE CROSSING home (02/12, v2). Data first: phases and cards here, the page follows.
// ?t=2026-12-03T15:00Z previews another moment. No supply, no spots, no ticket counts anywhere.
(() => {
  const root = document.getElementById('cx');
  if (!root) return;
  const OS = 'https://opensea.io/collection/weirdcats-nft/overview';
  const PH = [
    { k: 'free', g: 'Gate 1', n: 'Free Mint', o: Date.UTC(2026, 11, 3, 14), c: Date.UTC(2026, 11, 3, 20), p: 'Free', pn: 'gas only', w: 'For tickets stamped Free Mint' },
    { k: 'gtd', g: 'Gate 2', n: 'GTD', o: Date.UTC(2026, 11, 3, 20), c: Date.UTC(2026, 11, 4, 14), p: '0.006 ETH', pn: 'guaranteed spot', w: 'For tickets stamped GTD' },
    { k: 'fcfs', g: 'Gate 3', n: 'FCFS', o: Date.UTC(2026, 11, 4, 14), c: Date.UTC(2026, 11, 4, 20), p: '0.006 ETH', pn: 'first come, first served', w: 'For tickets stamped FCFS' },
    { k: 'public', g: 'Gate 4', n: 'Public', o: Date.UTC(2026, 11, 4, 20), c: null, p: '0.006 ETH', pn: 'no ticket needed', w: 'For everyone' },
  ];
  const CARDS = [
    ['leak', 'Chapter 1', 'The Leak', 'The cats leaked into four realities: District, Desktop, Felt and GIF.', 'ended'],
    ['quiz', 'Campaign', 'Weird IQ Test', 'Three rounds of trick questions and one final boss.', 'ended'],
    ['shelter', 'Campaign', 'Weird Shelter', 'Every cat in the shelter went home.', 'ended'],
    ['rush', 'Campaign', 'Final Rush', 'Seven days on one arcade board. Best run counted.', 'ended'],
    ['lastdance', 'Creator contest', 'Last Dance', 'Memes, GIFs and videos made by the weirdos.', 'ended'],
    ['terminal', 'Chapter 2', 'The Weirdlist', 'The printer is off. Your stamp decides your gate.', 'ended'],
    ['mint', 'Chapter 3', 'The Crossing', 'Genesis mint on Robinhood Chain. Dec 3 and 4.', 'now'],
    ['rooms', 'After the mint', 'Rooms airdrop', 'Holders get a room. A snapshot comes first.', 'later'],
    ['arcade', 'Chapter 4', 'The Arcade', 'The lights come on. Holders play first.', 'later'],
    ['fog', 'Chapter 5', '???', 'One door is still in the fog.', 'later'],
  ];
  const IMG = root.dataset.cards || './assets/roadmap-deck/', PETS = root.dataset.pets || IMG + 'pets/';
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- time ----
  let offset = 0;
  const q = new URLSearchParams(location.search).get('t');
  if (q && !isNaN(Date.parse(q))) offset = Date.parse(q) - Date.now();
  const now = () => Date.now() + offset;
  const $ = (s) => root.querySelector(s);
  const pad = (n) => String(n).padStart(2, '0');
  const DAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const utcD = (t) => { const d = new Date(t); return `${DAY[d.getUTCDay()]} ${d.getUTCDate()} ${MON[d.getUTCMonth()]}`; };
  const utcH = (t) => pad(new Date(t).getUTCHours()) + ':00 UTC';
  let tz = ''; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  // "Thu 3, 11:00" on the visitor's own clock, built by hand so every locale reads the same way round
  const local = (t) => { const d = new Date(t); try { return `${DAY[d.getDay()]} ${d.getDate()}, ${d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`; } catch (e) { return `${DAY[d.getDay()]} ${d.getDate()}, ${pad(d.getHours())}:${pad(d.getMinutes())}`; } };
  const state = (p, t) => t < p.o ? 'scheduled' : (p.c && t >= p.c ? 'departed' : 'boarding');
  const LBL = { scheduled: 'On time', boarding: 'Boarding', departed: 'Departed' };
  const split = (ms) => { let s = Math.max(0, ms / 1000 | 0); const d = s / 86400 | 0; s %= 86400; const h = s / 3600 | 0; s %= 3600; return [d, h, s / 60 | 0, s % 60]; };
  const short = (ms) => { const [d, h, m, s] = split(ms); return d ? `${d}d ${h}h` : h ? `${h}h ${pad(m)}m` : `${pad(m)}m ${pad(s)}s`; };
  const clock = (ms) => { const [d, h, m, s] = split(ms); return (d ? d + 'd ' : '') + `${pad(h)}:${pad(m)}:${pad(s)}`; };

  // ---- your stamp (kept in this browser only) ----
  let mine = null;
  try { const v = localStorage.getItem('cx-stamp'); if (PH.some((p) => p.k === v)) mine = v; } catch (e) {}
  const picks = [...root.querySelectorAll('.cx-pick button')];
  picks.forEach((b) => b.addEventListener('click', () => {
    mine = mine === b.dataset.k ? null : b.dataset.k;
    try { mine ? localStorage.setItem('cx-stamp', mine) : localStorage.removeItem('cx-stamp'); } catch (e) {}
    render();
  }));

  // ---- gates ----
  const z = (t) => new Date(t).toISOString().replace(/[-:]|\.\d{3}/g, '');
  const calEnd = (p) => p.c || p.o + 36e5;
  const gcal = (p) => 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(`Weird Cats: ${p.n} door opens`) + `&dates=${z(p.o)}/${z(calEnd(p))}&details=` + encodeURIComponent(`The Crossing, ${p.n}. Mint only on the official OpenSea drop: ${OS}`) + '&location=' + encodeURIComponent(OS);
  const ics = (p) => 'data:text/calendar;charset=utf-8,' + encodeURIComponent(['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Weird Cats//The Crossing//EN', 'BEGIN:VEVENT', `UID:crossing-${p.k}@weirdcats.xyz`, `DTSTAMP:${z(PH[0].o - 864e5)}`, `DTSTART:${z(p.o)}`, `DTEND:${z(calEnd(p))}`, `SUMMARY:Weird Cats: ${p.n} door opens`, `DESCRIPTION:The Crossing\\, ${p.n}. Mint only on the official OpenSea drop: ${OS}`, `URL:${OS}`, 'BEGIN:VALARM', 'TRIGGER:-PT15M', 'ACTION:DISPLAY', 'DESCRIPTION:The door opens in 15 minutes', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'].join('\r\n'));
  const gates = $('.cx-gates');
  PH.forEach((p) => {
    const a = document.createElement('article'); a.className = 'cx-gate'; a.dataset.k = p.k; if (!p.c) a.dataset.openEnd = ''; p.el = a;
    a.innerHTML = `<div class="cx-gate-top"><span class="cx-gn">${p.g}</span><span class="cx-st"></span></div><h3>${p.n}</h3><p class="cx-who">${p.w}</p>`
      + `<dl class="cx-rows"><div><dt>Opens</dt><dd>${utcD(p.o)} · ${utcH(p.o)}<small>${local(p.o)} your time</small></dd></div>`
      + `<div><dt>Closes</dt><dd>${p.c ? `${utcD(p.c)} · ${utcH(p.c)}<small>${local(p.c)} your time</small>` : 'No end time<small>Open until the last cat crosses</small>'}</dd></div>`
      + `<div><dt>Price</dt><dd>${p.p}<small>${p.pn}</small></dd></div></dl>`
      + `<p class="cx-eta"></p><div class="cx-prog"><i></i></div>`
      + `<p class="cx-cal">Remind me: <a href="${gcal(p)}" target="_blank" rel="noopener">Google Calendar</a><a href="${ics(p)}" download="weird-cats-${p.k}.ics">Apple / .ics</a></p>`;
    gates.appendChild(a);
  });
  if (tz) $('.cx-tz').innerHTML = `Your clock: <b>${tz.replace(/_/g, ' ')}</b>`;

  // ---- render, once a second ----
  const scene = $('.cx-scene'), status = $('.cx-status'), key = document.querySelector('.cx-key'), bar = $('.cx-bar'), fill = $('.cx-track-fill');
  const set = (el, v) => { if (el && el.textContent !== v) el.textContent = v; };
  const html = (el, v) => { if (el && el.__h !== v) { el.__h = v; el.innerHTML = v; } };
  let wasOpen = null;
  function render() {
    const t = now();
    PH.forEach((p) => {
      const s = state(p, t); p.s = s; p.el.dataset.s = s; set(p.el.querySelector('.cx-st'), LBL[s]);
      p.k === mine ? p.el.dataset.mine = '' : delete p.el.dataset.mine;
      set(p.el.querySelector('.cx-eta'), s === 'scheduled' ? 'Opens in ' + short(p.o - t) : s === 'departed' ? 'Door closed' : p.c ? 'Open now · closes in ' + short(p.c - t) : 'Open now · until the last cat crosses');
      p.el.querySelector('.cx-prog i').style.width = (s === 'scheduled' ? 0 : s === 'departed' || !p.c ? 100 : Math.round(100 * (t - p.o) / (p.c - p.o))) + '%';
    });
    picks.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.k === mine)));
    const live = PH.find((p) => p.s === 'boarding'), next = PH.find((p) => p.s === 'scheduled'), pub = PH[3], me = PH.find((p) => p.k === mine);

    // the track under "Departures": four equal stops, filled up to now
    const i = PH.indexOf(live); let f = 0;
    if (live) f = (i + (live.c ? (t - live.o) / (live.c - live.o) : .5)) / 4;
    fill.style.width = (f * 100).toFixed(2) + '%'; fill.hidden = !f;

    // the door follows the mint, not your stamp: open whenever any gate is boarding
    scene.classList.toggle('open', !!live);
    live ? root.dataset.live = live.k : delete root.dataset.live;
    set($('.cx-sign-t'), live ? `Open · ${live.n}` : `Closed · opens ${DAY[new Date(PH[0].o).getUTCDay()]} ${utcH(PH[0].o)}`);
    set($('.cx-cta-t'), live ? 'Mint on OpenSea' : 'See the drop on OpenSea');
    set($('.cx-bar-c'), live ? 'Mint' : 'OpenSea');
    if (key) { live ? key.dataset.live = '' : delete key.dataset.live; set(key.querySelector('.cx-kt'), live ? 'Mint live · ' + live.n : 'The Crossing · Dec 3'); }
    if (wasOpen === false && live) window.dispatchEvent(new CustomEvent('cx-open'));
    wasOpen = !!live;

    // the clock: counts to your gate when you picked a stamp, to the next gate when you did not
    let lbl, target, ph, note, isLive = false;
    const opens = (p) => `That is <b>${local(p.o)}</b> on your clock.`;
    if (me && me.s === 'scheduled') { lbl = 'Your door opens in'; target = me.o; ph = me; note = opens(me) + (live ? ` Right now the door is open for ${live.n}.` : ''); }
    else if (me && me.s === 'boarding') { isLive = true; ph = me; target = me.c; lbl = me.c ? 'Your door is open · closes in' : 'Your door is open'; note = me.c ? `Go now. ${me.n} closes at ${utcH(me.c)}, <b>${local(me.c)}</b> on your clock.` : 'No timer on this one. When the last cat crosses, the door closes.'; }
    else if (me) { ph = pub; isLive = pub.s === 'boarding'; target = isLive ? null : pub.o; lbl = isLive ? 'Public door is open' : 'Public door opens in'; note = `The ${me.n} door has closed. ` + (isLive ? 'Public is open for everyone until the last cat crosses.' : `Public opens for everyone: <b>${local(pub.o)}</b> on your clock.`); }
    else if (live) { isLive = true; ph = live; target = live.c; lbl = live.c ? 'Door open · closes in' : 'Door open · now crossing'; note = live.c ? `${live.n} closes at ${utcH(live.c)}.${next ? ` Next gate: ${next.n}.` : ''}` : 'No timer on this one. When the last cat crosses, the door closes.'; }
    else { ph = next || PH[0]; target = ph.o; lbl = 'The door opens in'; note = opens(ph); }
    status.dataset.state = isLive ? 'live' : 'soon';
    set($('.cx-lbl-t'), lbl); set($('.cx-phase'), ph.n);
    set($('.cx-utc'), isLive ? (ph.c ? `until ${utcD(ph.c)}, ${utcH(ph.c)}` : 'until sold out') : `${utcD(ph.o)}, ${utcH(ph.o)}`);
    html($('.cx-note'), note);
    const cd = $('.cx-cd'); cd.hidden = target == null;
    let left = 0;
    if (target != null) {
      left = target - t; const [d, h, m, s] = split(left);
      $('.cx-cd-d').hidden = !d; set($('.cx-d'), String(d)); set($('.cx-h'), pad(h)); set($('.cx-m'), pad(m)); set($('.cx-s'), pad(s));
      cd.setAttribute('aria-label', `${lbl}: ${short(left)}`);
    }
    status.classList.toggle('last', !isLive && target != null && left < 6e5);
    html($('.cx-bar-t'), target != null ? `${isLive ? ph.n + ' closes in' : ph.n + ' opens in'} <b>${clock(left)}</b>` : `<b>${ph.n}</b> is open`);
    const cal = $('.cx-calbtn'); if (cal) cal.hidden = PH.every((p) => p.s !== 'scheduled');
  }
  render(); setInterval(render, 1000);
  // previews can move the clock: dispatchEvent(new CustomEvent('cx-sim', { detail: <ms since epoch> | null }))
  addEventListener('cx-sim', (e) => { offset = e.detail == null ? 0 : e.detail - Date.now(); render(); });

  // ---- the bar on small screens: shows once the mint button scrolls away ----
  const cta = $('.cx-cta'); let tick = 0;
  const barCheck = () => { tick = 0; bar.hidden = cta.getBoundingClientRect().bottom > 0; };
  addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(barCheck); }, { passive: true }); barCheck();

  // ---- copy the contract ----
  root.querySelectorAll('.cx-copy').forEach((b) => b.addEventListener('click', () => {
    const done = () => { b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Copy'; }, 1600); };
    navigator.clipboard ? navigator.clipboard.writeText(b.dataset.copy).then(done, () => {}) : 0;
  }));

  // ---- the two door leaves and the light, cut from the portal art (1672 x 941 grid): doorway x 645..1030, bottom 752, arch top ~210 ----
  const X = (v) => (v / 1672 * 100).toFixed(2) + '%', Y = (v) => (v / 941 * 100).toFixed(2) + '%';
  const cx = 837, cy = 400, rx = 193, ry = 190;
  const arc = (a0, a1) => { const pts = []; for (let i = 0; i <= 16; i++) { const a = a0 + (a1 - a0) * i / 16; pts.push(`${X(cx + rx * Math.cos(a))} ${Y(cy - ry * Math.sin(a))}`); } return pts; };
  const poly = (p) => `polygon(${p.join(',')})`;
  $('.cx-leaf.l').style.clipPath = poly([`${X(645)} ${Y(752)}`, `${X(645)} ${Y(400)}`, ...arc(Math.PI, Math.PI / 2), `${X(cx)} ${Y(752)}`]);
  $('.cx-leaf.r').style.clipPath = poly([`${X(cx)} ${Y(752)}`, ...arc(Math.PI / 2, 0), `${X(1030)} ${Y(400)}`, `${X(1030)} ${Y(752)}`]);
  $('.cx-light').style.clipPath = poly([`${X(645)} ${Y(752)}`, `${X(645)} ${Y(400)}`, ...arc(Math.PI, 0), `${X(1030)} ${Y(400)}`, `${X(1030)} ${Y(752)}`]);
  // a closed door answers a tap: it opens a crack, then shuts (the link still goes to the drop page)
  $('.cx-doorlink').addEventListener('pointerdown', () => { if (!scene.classList.contains('open')) { scene.classList.add('knock'); setTimeout(() => scene.classList.remove('knock'), 900); } });

  // ---- stars and sparks (decor) ----
  const rnd = (() => { let s = 2022; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const stars = $('.cx-stars');
  for (let i = 0; i < 46; i++) { const e = document.createElement('i'); e.style.left = (rnd() * 100).toFixed(2) + '%'; e.style.top = (rnd() * 62).toFixed(2) + '%'; const r = rnd(); if (r > .8) { e.className = 'b'; e.style.animationDelay = (rnd() * -2.6).toFixed(2) + 's'; } else if (r > .68) e.className = 'c'; stars.appendChild(e); }
  const sparks = $('.cx-sparks');
  for (let i = 0; i < 14; i++) { const e = document.createElement('i'); e.style.left = (6 + rnd() * 88).toFixed(1) + '%'; e.style.setProperty('--dx', ((rnd() - .5) * 60).toFixed(0) + 'px'); e.style.setProperty('--h', (90 + rnd() * 150).toFixed(0)); e.style.animationDelay = (rnd() * -3.2).toFixed(2) + 's'; e.style.animationDuration = (2.4 + rnd() * 1.8).toFixed(2) + 's'; sparks.appendChild(e); }

  // ---- Codex Pets from the original atlas (8 x 11 cells of 192 x 208): row 0 idle (7 frames), row 3 wave (4), rows 9/10 = the 16 look directions ----
  const pets = [...root.querySelectorAll('.cx-pet[data-pet]')].map((el, i) => { el.style.backgroundImage = `url(${PETS}${el.dataset.pet}.webp)`; el.style.backgroundSize = '800% 1100%'; return { el, i, wave: 0 }; });
  const fr = (p, r, c) => { const v = r * 8 + c; if (p.f !== v) { p.f = v; p.el.style.backgroundPosition = `${c / 7 * 100}% ${r / 10 * 100}%`; } };
  let ptr = null, seen = true;
  addEventListener('pointermove', (e) => { ptr = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  addEventListener('pointerdown', (e) => { ptr = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  if ('IntersectionObserver' in window) new IntersectionObserver((es) => { seen = es[es.length - 1].isIntersecting; }).observe(scene);
  addEventListener('cx-open', () => { const t = performance.now(); pets.forEach((p) => { p.wave = t + 400 + p.i * 180; }); });   // the door opens: each cat waves once, from the atlas
  const STEP = 170;
  (function loop(t) {
    if (seen && !document.hidden) for (const p of pets) {
      if (p.wave && t >= p.wave && !RM) { const k = Math.floor((t - p.wave) / STEP); if (k < 8) { fr(p, 3, k % 4); continue; } p.wave = 0; }
      let looked = false;
      if (ptr && t - ptr.t < 4000) { const b = p.el.getBoundingClientRect(), dx = ptr.x - (b.left + b.width / 2), dy = ptr.y - (b.top + b.height * .42), r = Math.hypot(dx, dy);
        if (r > 24 && r < 420) { const d = Math.round(((Math.atan2(dx, -dy) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 8)) % 16; fr(p, d < 8 ? 9 : 10, d % 8); looked = true; } }
      if (!looked) fr(p, 0, RM ? 6 : Math.floor(t / STEP + p.i * 2) % 7);
    }
    requestAnimationFrame(loop);
  })(0);

  // ---- the road: ended campaigns, the door, what comes after (no counters, no numbers) ----
  const STAMP = { ended: 'Ended', now: 'Now', later: 'Soon' };
  const rail = $('.cx-rail');
  CARDS.forEach(([img, k, t, d, s]) => { const c = document.createElement('article'); c.className = 'cx-card'; c.dataset.s = s;
    c.innerHTML = `<img src="${IMG}${img}.webp" alt="" loading="lazy" width="480" height="270"><span class="cx-stamp">${STAMP[s]}</span><div class="cx-in"><span class="cx-k">${k}</span><h3>${t}</h3><p>${d}</p></div>`; rail.appendChild(c); });
  const step = (dir) => rail.scrollBy({ left: dir * (rail.querySelector('.cx-card').offsetWidth + 16), behavior: RM ? 'auto' : 'smooth' });
  $('.cx-prev').addEventListener('click', () => step(-1)); $('.cx-next').addEventListener('click', () => step(1));
  rail.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
  const center = () => { const n = rail.querySelector('[data-s="now"]'); rail.scrollLeft = Math.max(0, n.offsetLeft - rail.clientWidth / 2 + n.offsetWidth / 2); };
  document.readyState === 'complete' ? center() : addEventListener('load', center);
})();
