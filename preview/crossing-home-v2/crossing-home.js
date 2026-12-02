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
  const ART = $('.cx-base').getAttribute('src');
  PH.forEach((p) => {
    const a = document.createElement('article'); a.className = 'cx-gate'; a.dataset.k = p.k; if (!p.c) a.dataset.openEnd = ''; p.el = a;
    const hm = (t) => utcH(t).replace(' UTC', ''), lt = (t) => local(t).split(', ');
    a.innerHTML = `<div class="cx-g-art"><div class="cx-g-mini"><img src="${ART}" alt="" loading="lazy" width="1254" height="706"><i class="cx-g-light"></i></div><span class="cx-gn">${p.g}</span><span class="cx-st"></span></div>`
      + `<div class="cx-g-body"><h3>${p.n}</h3><p class="cx-who">${p.w}</p>`
      + `<div class="cx-g-time"><div><span>Opens · ${utcD(p.o).slice(0, -4)}</span><b>${hm(p.o)}<small>UTC</small></b><em>${lt(p.o)[1]} your time${lt(p.o)[0].slice(0, 3) !== utcD(p.o).slice(0, 3) ? ' (' + lt(p.o)[0] + ')' : ''}</em></div>`
      + `<i class="cx-g-arrow" aria-hidden="true"></i>`
      + (p.c ? `<div><span>Closes · ${utcD(p.c).slice(0, -4)}</span><b>${hm(p.c)}<small>UTC</small></b><em>${lt(p.c)[1]} your time${lt(p.c)[0].slice(0, 3) !== utcD(p.c).slice(0, 3) ? ' (' + lt(p.c)[0] + ')' : ''}</em></div>` : `<div><span>Closes</span><b class="cx-g-inf">Sold out</b><em>when the last cat crosses</em></div>`) + `</div>`
      + `<div class="cx-g-foot"><span class="cx-g-price"><b>${p.p}</b><span>${p.pn}</span></span><span class="cx-eta"></span></div>`
      + `<p class="cx-cal"><a href="${gcal(p)}" target="_blank" rel="noopener">+ Google Calendar</a><a href="${ics(p)}" download="weird-cats-${p.k}.ics">+ Apple / .ics</a></p></div>`
      + `<div class="cx-prog"><i></i></div>`;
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
      set(p.el.querySelector('.cx-eta'), s === 'scheduled' ? 'in ' + short(p.o - t) : s === 'departed' ? 'Closed' : p.c ? short(p.c - t) + ' left' : 'Open now');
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
    after(t, live, me, isLive ? null : target);
  }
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
  // ---- stars and sparks (decor) ----
  const rnd = (() => { let s = 2022; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const stars = $('.cx-stars');
  for (let i = 0; i < 46; i++) { const e = document.createElement('i'); e.style.left = (rnd() * 100).toFixed(2) + '%'; e.style.top = (rnd() * 62).toFixed(2) + '%'; const r = rnd(); if (r > .8) { e.className = 'b'; e.style.animationDelay = (rnd() * -2.6).toFixed(2) + 's'; } else if (r > .68) e.className = 'c'; stars.appendChild(e); }
  const sparks = $('.cx-sparks');
  for (let i = 0; i < 14; i++) { const e = document.createElement('i'); e.style.left = (6 + rnd() * 88).toFixed(1) + '%'; e.style.setProperty('--dx', ((rnd() - .5) * 60).toFixed(0) + 'px'); e.style.setProperty('--h', (90 + rnd() * 150).toFixed(0)); e.style.animationDelay = (rnd() * -3.2).toFixed(2) + 's'; e.style.animationDuration = (2.4 + rnd() * 1.8).toFixed(2) + 's'; sparks.appendChild(e); }

  // ---- Codex Pets from the original atlas (8 x 11 cells of 192 x 208): row 0 idle (7 frames), row 3 wave (4), rows 9/10 = the 16 look directions ----
  const pets = [...root.querySelectorAll('.cx-pet[data-pet]')].map((el, i) => { el.style.backgroundImage = `url(${PETS}${el.dataset.pet}.webp)`; el.style.backgroundSize = '800% 1100%'; return { el, i, wave: 0, jump: 0 }; });
  pets.forEach((p) => p.el.addEventListener('click', () => { if (!p.jump) p.jump = performance.now(); }));
  const fr = (p, r, c) => { const v = r * 8 + c; if (p.f !== v) { p.f = v; p.el.style.backgroundPosition = `${c / 7 * 100}% ${r / 10 * 100}%`; } };
  let ptr = null, seen = true;
  addEventListener('pointermove', (e) => { ptr = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  addEventListener('pointerdown', (e) => { ptr = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  if ('IntersectionObserver' in window) new IntersectionObserver((es) => { seen = es[es.length - 1].isIntersecting; }).observe(scene);
  addEventListener('cx-open', () => { const t = performance.now(); pets.forEach((p) => { p.wave = t + 400 + p.i * 180; }); });   // the door opens: each cat waves once, from the atlas
  const STEP = 170;
  requestAnimationFrame(function loop(t) {
    if (seen && !document.hidden) for (const p of pets) {
      if (p.jump) { const k = Math.floor((t - p.jump) / STEP); if (k < 5) { fr(p, 4, k); continue; } p.jump = 0; }   // tap a cat: it jumps once, from the atlas
      if (p.wave && t >= p.wave && !RM) { const k = Math.floor((t - p.wave) / STEP); if (k < 8) { fr(p, 3, k % 4); continue; } p.wave = 0; }
      let looked = false;
      if (ptr && t - ptr.t < 4000) { const b = p.el.getBoundingClientRect(), dx = ptr.x - (b.left + b.width / 2), dy = ptr.y - (b.top + b.height * .42), r = Math.hypot(dx, dy);
        if (r > 24 && r < 420) { const d = Math.round(((Math.atan2(dx, -dy) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 8)) % 16; fr(p, d < 8 ? 9 : 10, d % 8); looked = true; } }
      if (!looked) fr(p, 0, RM ? 6 : Math.floor(t / STEP + p.i * 2) % 7);
    }
    if (seen && !document.hidden) runners(t);
    requestAnimationFrame(loop);
  });

  // ---- the door answers ----
  const say = $('.cx-say'), door = $('.cx-doorlink'); let sayT = 0, knocks = 0;
  const speak = (txt, ms = 2600) => { say.hidden = true; void say.offsetWidth; say.textContent = txt; say.hidden = false; clearTimeout(sayT); sayT = setTimeout(() => { say.hidden = true; }, ms); };
  const flag = (cls, ms) => { scene.classList.remove(cls); void scene.offsetWidth; scene.classList.add(cls); setTimeout(() => scene.classList.remove(cls), ms); };
  const LINES = ['Knock knock. Not yet.', 'We are still packing.', () => `The door opens ${utcD(PH[0].o)}, ${utcH(PH[0].o)}.`, 'Do you have a stamp? Show it at the gate.', 'Beanie is counting the boxes. Again.', 'Please stop. The lanterns are sleeping.', 'Fine. One peek.', 'That was it. No more peeks.'];
  const MORE = ['Still closed.', 'The cats can hear you.', 'Bring snacks next time.', 'Try the lanterns instead.', 'Your ticket knows your gate.', 'Nobody home. Yet.'];
  const flash = (el) => { if (RM) return; const b = (el || scene).getBoundingClientRect(), f = document.createElement('div'); f.className = 'cx-flash'; f.style.setProperty('--fx', (b.left + b.width / 2) + 'px'); f.style.setProperty('--fy', (b.top + b.height / 2) + 'px'); root.appendChild(f); setTimeout(() => f.remove(), 1200); };
  door.addEventListener('click', (e) => {
    if (scene.classList.contains('open')) { flash(door); return; }   // open: you walk into the light, the link opens the drop
    e.preventDefault();
    const line = knocks < LINES.length ? LINES[knocks] : MORE[(knocks - LINES.length) % MORE.length]; knocks++;
    flag('knock', 340); flag('peep', 2400); speak(typeof line === 'function' ? line() : line);
    if (knocks === 7) { flag('crack', 1500); pets.forEach((p, i) => { p.jump = performance.now() + i * 120; }); }
  });
  // lanterns: lights out, and something is watching from the bushes
  root.querySelectorAll('.cx-lamp').forEach((b) => b.addEventListener('click', () => {
    const dark = !('dark' in root.dataset); dark ? root.dataset.dark = '' : delete root.dataset.dark;
    speak(dark ? 'Who turned off the lights?' : 'Thank you. Do not do that again.');
  }));
  addEventListener('cx-open', () => { flash(door); speak('The door is open. Walk in.', 4200); });

  // the cats crossing: while a gate is boarding, cats run up the path and into the light (atlas rows 1 and 2, 120 ms a frame like the site)
  const RUN = [], NAMES = ['lucky', 'beanie', 'glitch']; let lastRun = 0, runN = 0;
  function runners(t) {
    if (RM) return;
    if (scene.classList.contains('open') && RUN.length < 3 && t - lastRun > 2300) {
      lastRun = t; const dir = runN % 2 ? -1 : 1, el = document.createElement('div'); el.className = 'cx-run';
      el.style.backgroundImage = `url(${PETS}${NAMES[runN++ % 3]}.webp)`; scene.appendChild(el); RUN.push({ el, dir, t0: t });
    }
    const W = scene.clientWidth, H = scene.clientHeight;
    for (let i = RUN.length - 1; i >= 0; i--) {
      const r = RUN[i], k = (t - r.t0) / 4200;
      if (k >= 1) { r.el.remove(); RUN.splice(i, 1); continue; }
      const x0 = r.dir > 0 ? .08 : .80, x = x0 + (.4425 - x0) * k, y = k < .45 ? 0 : (k - .45) / .55 * .2, s = k < .45 ? 1 : 1 - (k - .45) / .55 * .5;
      r.el.style.transform = `translate(${(x * W).toFixed(1)}px, ${(-y * H).toFixed(1)}px) scale(${s.toFixed(3)})`;
      r.el.style.opacity = k < .08 ? (k / .08).toFixed(2) : k > .86 ? ((1 - k) / .14).toFixed(2) : '1';
      const c = Math.floor(t / 120) % 8; r.el.style.backgroundPosition = `${c / 7 * 100}% ${(r.dir > 0 ? 1 : 2) * 10}%`;
    }
  }

  // ---- boarding pass ----
  const pass = $('.cx-pass'), nameIn = $('#cx-name'); let passFor = null;
  const RB = ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff'], LOGO = root.dataset.logo || './assets/dark-preview/weird-cats-logo-2026-w400.webp';
  const PASS = { free: { lines: ['FREE', 'MINT'], ink: '#ffd400', pet: 'lucky' }, gtd: { lines: ['GTD'], ink: '#00d9cc', pet: 'glitch' }, fcfs: { lines: ['FCFS'], ink: '#64e000', pet: 'beanie' }, public: { lines: ['PUBLIC'], ink: '#2f9bff', pet: 'smoke-idle' } };
  const passPet = document.createElement('div'); passPet.className = 'cx-pass-pet'; passPet.setAttribute('aria-hidden', 'true'); passPet.appendChild(document.createElement('i')); $('.cx-pass-seat').after(passPet);
  try { nameIn.value = (localStorage.getItem('cx-name') || '').replace(/[^A-Za-z0-9_]/g, '').slice(0, 15); } catch (e) {}
  const tweet = (p) => { const n = nameIn.value; return 'https://x.com/intent/post?text=' + encodeURIComponent(`My boarding pass for The Crossing is ready.\n\n${p.g} · ${p.n}\n${utcD(p.o)}, ${utcH(p.o)}\n\n${n ? 'Passenger: @' + n + '\n' : ''}@weirdcats_nft`) + '&url=' + encodeURIComponent('https://weirdcats.xyz/'); };
  nameIn.addEventListener('input', () => { nameIn.value = nameIn.value.replace(/[^A-Za-z0-9_]/g, ''); try { localStorage.setItem('cx-name', nameIn.value); } catch (e) {} const p = PH.find((x) => x.k === mine); if (p) $('.cx-pass-x').href = tweet(p); });
  $('.cx-pass-save').addEventListener('click', async () => {
    const p = PH.find((x) => x.k === mine); if (!p) return;
    try { await document.fonts.load("700 40px 'Pixelify Sans'"); await document.fonts.load("400 20px 'Silkscreen'"); } catch (e) {}
    const c = document.createElement('canvas'); c.width = 1200; c.height = 630; const g = c.getContext('2d');
    const PX = "'Pixelify Sans', monospace", LB = "'Silkscreen', monospace", st = PASS[p.k], gate = p.g.replace('Gate ', '');
    const pic = (s) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = s; });
    const [logo, pet] = await Promise.all([pic(LOGO), pic(PETS + st.pet + '.webp')]);
    const rnd = (str) => { let h = 2166136261; for (const ch of str) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return () => { h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296; }; };
    const frame = (x, y, w, h, t) => { const bw = Math.ceil(w / 6), bh = Math.ceil(h / 6); RB.forEach((col, i) => { g.fillStyle = col; g.fillRect(x + i * bw, y, Math.min(bw, w - i * bw), t); g.fillRect(x + w - (i + 1) * bw, y + h - t, Math.min(bw, w - i * bw), t); g.fillRect(x + w - t, y + i * bh, t, Math.min(bh, h - i * bh)); g.fillRect(x, y + h - (i + 1) * bh, t, Math.min(bh, h - i * bh)); }); };
    const X = 56, Y = 66, W = 1080, H = 490, SX = 856, SW = 280, L = X + 32, R = SX - 30, cx = SX + SW / 2, rand = rnd('A' + p.k);
    g.imageSmoothingEnabled = false; g.fillStyle = '#0c0d0f'; g.fillRect(0, 0, 1200, 630);
    for (let i = 0; i < 70; i++) { g.fillStyle = rand() < .2 ? RB[(rand() * 6) | 0] : `rgba(246,247,245,${.1 + rand() * .25})`; const s = rand() < .2 ? 4 : 2; g.fillRect((rand() * 1200) | 0, (rand() * 630) | 0, s, s); }
    g.save(); g.filter = 'blur(16px)'; g.globalAlpha = .85; frame(X - 10, Y - 10, W + 20, H + 20, 16); g.restore();
    frame(X - 8, Y - 8, W + 16, H + 16, 8); g.fillStyle = '#12151a'; g.fillRect(X, Y, W, H);
    for (let i = 0; i < 46; i++) { g.fillStyle = rand() < .2 ? RB[(rand() * 6) | 0] : `rgba(246,247,245,${.08 + rand() * .2})`; g.fillRect(X + ((rand() * W) | 0), Y + ((rand() * H) | 0), 2, 2); }
    g.fillStyle = '#0c0d0f'; for (const y of [Y - 8, Y + H + 8]) { g.beginPath(); g.arc(SX, y, 18, 0, 7); g.fill(); }
    g.fillStyle = '#3a4048'; for (let y = Y + 28; y < Y + H - 22; y += 22) g.fillRect(SX - 2, y, 4, 12);
    if (logo) g.drawImage(logo, L, Y + 22, 194, 34); else { g.fillStyle = '#f6f7f5'; g.font = `700 30px ${PX}`; g.fillText('WEIRD CATS', L, Y + 50); }
    g.textAlign = 'right'; g.fillStyle = '#ffe900'; g.font = `700 20px ${LB}`; g.fillText('BOARDING PASS', R, Y + 46); g.textAlign = 'left';
    g.globalAlpha = .9; RB.forEach((col, i) => { g.fillStyle = col; g.fillRect(Math.round(L + i * (R - L) / 6), Y + 72, Math.ceil((R - L) / 6), 4); }); g.globalAlpha = 1;
    g.fillStyle = '#f6f7f5'; g.font = `700 96px ${PX}`; g.fillText('WLT', L - 4, Y + 176); g.textAlign = 'right'; g.fillText('RHC', R, Y + 176); g.textAlign = 'left';
    for (let x = 330, i = 0; x < 560; x += 22, i++) { g.fillStyle = RB[i % 6]; g.fillRect(x, Y + 138, 12, 6); }
    g.fillStyle = '#f6f7f5'; g.beginPath(); g.moveTo(566, Y + 124); g.lineTo(592, Y + 141); g.lineTo(566, Y + 158); g.fill();
    g.fillStyle = '#a1a6ad'; g.font = `400 16px ${LB}`; g.fillText('THE WEIRDLIST', L, Y + 204); g.textAlign = 'right'; g.fillText('ROBINHOOD CHAIN', R, Y + 204); g.textAlign = 'center'; g.fillText('THE CROSSING · GENESIS MINT', 461, Y + 118); g.textAlign = 'left';
    const F = [['PASSENGER', nameIn.value ? '@' + nameIn.value : 'A WEIRDO', L, Y + 262, 40, 330], ['GATE', gate, 470, Y + 262, 64, 90], ['BOARDS', `${utcD(p.o)} · ${utcH(p.o)}`, L, Y + 362, 38, 480], ['FARE', p.p, 610, Y + 362, 38, 220]];
    for (const [k, v, x, y, s, mw] of F) { g.fillStyle = '#ffe900'; g.font = `400 16px ${LB}`; g.fillText(k, x, y); g.fillStyle = '#f6f7f5'; let fs = s; g.font = `700 ${fs}px ${PX}`; while (g.measureText(v).width > mw && fs > 20) { fs -= 2; g.font = `700 ${fs}px ${PX}`; } g.fillText(v, x, y + (s > 50 ? 56 : 44)); }
    g.fillStyle = '#ffe900'; g.font = `400 16px ${LB}`; g.fillText('STAMP', 610, Y + 262);
    { // the rubber stamp, in pixel blocks with worn ink
      const size = st.lines.length > 1 ? 22 : st.lines[0].length > 4 ? 28 : 34, o = document.createElement('canvas'), q = o.getContext('2d'); q.font = `700 ${size}px ${LB}`;
      const tw = Math.max(...st.lines.map((l) => q.measureText(l).width)), lh = size * 1.02, u = Math.max(4, Math.round(size / 9));
      const w = Math.ceil((tw + u * 12) / u) * u, h = Math.ceil((st.lines.length * lh + u * 8) / u) * u; o.width = w; o.height = h;
      q.fillStyle = st.ink; q.fillRect(0, 0, w, h); q.clearRect(u * 2, u * 2, w - u * 4, h - u * 4); q.fillRect(u * 3, u * 3, w - u * 6, h - u * 6); q.clearRect(u * 4, u * 4, w - u * 8, h - u * 8);
      for (let y = u * 2; y < h - u * 2; y += u * 3) { q.clearRect(0, y, u, u); q.clearRect(w - u, y, u, u); }
      q.font = `700 ${size}px ${LB}`; q.textAlign = 'center'; q.textBaseline = 'middle'; st.lines.forEach((l, i) => q.fillText(l, w / 2, h / 2 + (i - (st.lines.length - 1) / 2) * lh + size * .04));
      const r = rnd(st.lines.join('') + st.ink); q.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < (w * h) / 700; i++) { const s = r() < .25 ? u : u / 2; q.fillRect(Math.floor(r() * w / s) * s, Math.floor(r() * h / s) * s, s, s); }
      g.save(); g.translate(718, Y + 300); g.rotate(-7 * Math.PI / 180); g.globalAlpha = .94; g.drawImage(o, -w / 2, -h / 2); g.restore();
    }
    g.fillStyle = '#a1a6ad'; g.font = `400 15px ${LB}`; g.fillText('WEIRDCATS.XYZ · MINT ONLY ON THE OFFICIAL OPENSEA DROP', L, Y + 462);
    g.fillStyle = '#f6f7f5'; { let x = SX + 34; const r = rnd('bar' + p.k); while (x < SX + SW - 34) { const w = 2 + ((r() * 3) | 0) * 2; if (r() > .3) g.fillRect(x, Y + 26, w, 56); x += w + 3; } }
    g.textAlign = 'center'; g.fillStyle = '#a1a6ad'; g.font = `400 15px ${LB}`; g.fillText('SEAT: ANY BOX', cx, Y + 108);
    for (let k = 0, rr = 104; k < 3; k++, rr -= 12) { g.globalAlpha = .9 - k * .22; for (let a = 0; a < Math.PI * 2; a += .035) { g.fillStyle = RB[Math.floor(((a / (Math.PI * 2)) * 6 + k) % 6)]; g.fillRect(Math.round((cx + Math.cos(a) * rr) / 4) * 4, Math.round((Y + 222 + Math.sin(a) * rr) / 4) * 4, 4, 4); } } g.globalAlpha = 1;
    if (pet) g.drawImage(pet, 0, 0, 192, 208, cx - 96, Y + 110, 192, 208);
    g.fillStyle = '#f6f7f5'; g.font = `700 72px ${PX}`; g.fillText('GATE ' + gate, cx, Y + 404); g.font = `700 24px ${PX}`; g.fillStyle = '#00eadb'; g.fillText('@weirdcats_nft', cx, Y + 452); g.textAlign = 'left';
    c.toBlob((b) => { if (!b) return; const u = URL.createObjectURL(b), a = document.createElement('a'); a.href = u; a.download = `weird-cats-boarding-pass-${p.k}.png`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 4000); }, 'image/png');
  });

  // runs at the end of every render
  const ten = $('.cx-ten'); let tenV = -1;
  function after(t, live, me, opensAt) {
    if (me) {
      if (passFor !== me.k) { passFor = me.k; pass.hidden = true; void pass.offsetWidth; pass.dataset.k = me.k; pass.style.setProperty('--ink', PASS[me.k].ink); const pi = passPet.firstChild; pi.style.backgroundImage = `url(${PETS}${PASS[me.k].pet}.webp)`; pi.style.backgroundSize = me.k === 'public' ? '800% 100%' : '800% 1100%'; }
      pass.hidden = false; set($('.cx-pass-gate'), me.g.replace('Gate ', '')); set($('.cx-pass-stamp'), me.k === 'public' ? 'None needed' : me.n);
      set($('.cx-pass-utc'), `${utcD(me.o)} · ${utcH(me.o)}`); set($('.cx-pass-loc'), local(me.o)); set($('.cx-pass-fare'), me.p);
      const u = tweet(me), x = $('.cx-pass-x'); if (x.getAttribute('href') !== u) x.href = u;
      html($('.cx-pick-t'), 'Your boarding pass is ready. <a href="#cx-pass">See it ▾</a>');
    } else { passFor = null; pass.hidden = true; html($('.cx-pick-t'), 'Pick one and the clock counts to your door.'); }
    // the last ten seconds before a door opens: one big number over the door
    const s = opensAt != null ? Math.ceil((opensAt - t) / 1000) : 0;
    if (s >= 1 && s <= 10 && !RM) { if (tenV !== s) { tenV = s; ten.textContent = s; ten.hidden = false; ten.classList.remove('tick'); void ten.offsetWidth; ten.classList.add('tick'); } }
    else if (tenV !== -1) { tenV = -1; ten.hidden = true; }
  }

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

  render(); setInterval(render, 1000);
})();
