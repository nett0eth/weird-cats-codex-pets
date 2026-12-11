// DOM layer: district banner, name tag, cat card, collection
// and the fast-travel fade. The canvas never draws text.

import { CELL_H, CELL_W, DRAWN_HEAD_TURN_NUMBERS, NEUTRAL, ROWS, atlasUrl } from './sprites.js';
import { makeDraggable } from './drag.js';
import { buildShareText, pickShareVariant, shareableUrl } from './share.js';

const $ = (selector) => document.querySelector(selector);

const PAW = [
  '....kk.kk....',
  '...kwwkwwk...',
  '.kk.kk.kk.kk.',
  'kwwk.....kwwk',
  '.kk..kkk..kk.',
  '....kwwwk....',
  '...kwwwwwk...',
  '..kwwwwwwwk..',
  '..kwwwwwwwk..',
  '...kkkkkkk...',
];

// Pixel paw cursor (normal + over-a-cat), drawn at 2× and installed as CSS vars.
function installCursors() {
  const make = (fill) => {
    const c = document.createElement('canvas');
    c.width = PAW[0].length * 2;
    c.height = PAW.length * 2;
    const g = c.getContext('2d');
    PAW.forEach((row, y) => [...row].forEach((ch, x) => {
      if (ch === '.') return;
      g.fillStyle = ch === 'k' ? '#0d0b16' : fill;
      g.fillRect(x * 2, y * 2, 2, 2);
    }));
    return `url(${c.toDataURL()}) 13 10`;
  };
  document.documentElement.style.setProperty('--cursor', `${make('#fff4dd')}, crosshair`);
  document.documentElement.style.setProperty('--cursor-cat', `${make('#ff7ab6')}, pointer`);
}

export function createUI({ world, cats, isMet, isExplorer, getCompletionTime, onTravel, onDistrict, onMode, onPlayAs, onCatState, onGlobalState }) {
  const tag = $('#tag');
  const banner = $('#district-banner');
  const card = $('#card');
  const cardSprite = $('#card-sprite');
  const collection = $('#collection');
  const list = $('#collection-list');
  const fade = $('#fade');
  const progress = $('#progress');
  const progressChip = progress.closest('.progress');
  const achievement = $('#achievement');
  let cardCat = null;
  let cardTimer = null;
  let bannerTimer = null;
  let firstDistrictBanner = true;
  let lastShareVariant = -1;
  installCursors();
  // Card (by its artwork) and collection (by its header) can be dragged aside.
  makeDraggable(card, card.querySelector('.card-art'), 'card');
  makeDraggable(collection, collection.querySelector('header'), 'collection');

  // District nav (fast travel).
  const districtNav = $('#district-nav');
  for (const district of world.districts) {
    const button = document.createElement('button');
    button.type = 'button';
    button.innerHTML = `<span>${district.num}</span>${district.name}`;
    button.addEventListener('click', () => onDistrict(district));
    districtNav.append(button);
  }

  $('#overview').addEventListener('click', () => onMode(document.body.dataset.mode === 'overview' ? 'follow' : 'overview'));
  $('#open-collection').addEventListener('click', () => {
    $('#install').hidden = true;
    renderCollection();
    collection.hidden = false;
    collection.querySelector('button.row')?.focus();
  });
  $('#close-collection').addEventListener('click', () => { collection.hidden = true; });
  // After all 25 cats are found the "Get your card" bar stays for good. Until
  // the card is shared, downloaded or copied once, it and the 25/25 chip pulse.
  const CLAIMED_KEY = 'weird-cats-district:card-claimed';
  const claim = $('#claim-card');
  let complete = false;
  let claimed = false;
  try { claimed = localStorage.getItem(CLAIMED_KEY) === '1'; } catch { /* private mode */ }
  const syncClaim = () => {
    const nudge = complete && !claimed;
    claim.hidden = !complete || !achievement.hidden;
    claim.classList.toggle('is-claimed', claimed);
    progressChip.classList.toggle('is-claim', nudge);
  };
  const markClaimed = () => {
    claimed = true;
    try { localStorage.setItem(CLAIMED_KEY, '1'); } catch { /* private mode */ }
    syncClaim();
  };
  claim.addEventListener('click', () => openAchievement());

  // "YOU WIN!" band across the middle of the screen.
  const win = $('#you-win');
  let winTimer = null;
  const hideWin = () => { clearTimeout(winTimer); win.hidden = true; win.classList.remove('is-on'); };
  win.querySelector('button').addEventListener('click', () => { hideWin(); openAchievement(); });
  // Coming back with all 25 found: the band plays once per visit (every load
  // while the card is still unclaimed).
  const WIN_VISIT_KEY = 'weird-cats-district:win-this-visit';
  function celebrate(openAfter) {
    if (!openAfter) {
      let seen = false;
      try {
        seen = sessionStorage.getItem(WIN_VISIT_KEY) === '1';
        sessionStorage.setItem(WIN_VISIT_KEY, '1');
      } catch { /* private mode */ }
      if (seen && claimed) return;
    }
    closeCard();
    collection.hidden = true;
    win.hidden = false;
    requestAnimationFrame(() => win.classList.add('is-on'));
    clearTimeout(winTimer);
    winTimer = setTimeout(() => {
      hideWin();
      if (openAfter) openAchievement();
    }, openAfter ? 3200 : 4200);
  }
  ['#share-x', '.photo-download', '#copy-achievement'].forEach((sel) => $(sel).addEventListener('click', markClaimed));

  $('#close-achievement').addEventListener('click', () => { achievement.hidden = true; syncClaim(); });
  progressChip.addEventListener('click', () => { if (progressChip.classList.contains('is-complete')) openAchievement(); });
  progressChip.addEventListener('keydown', (event) => {
    if (progressChip.classList.contains('is-complete') && (event.key === 'Enter' || event.key === ' ')) {
      event.preventDefault();
      openAchievement();
    }
  });
  $('#close-card').addEventListener('click', closeCard);
  $('#play-as').addEventListener('click', () => { if (cardCat) onPlayAs(cardCat); });

  // Card state buttons (per cat).
  document.querySelectorAll('#card-states button').forEach((button) => {
    button.addEventListener('click', () => {
      if (!cardCat) return;
      onCatState(cardCat, button.dataset.state);
      playCardState(button.dataset.state);
    });
  });

  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); } catch {
      const helper = document.createElement('textarea');
      helper.value = text;
      document.body.append(helper);
      helper.select();
      document.execCommand('copy');
      helper.remove();
    }
  }

  function achievementText() {
    lastShareVariant = pickShareVariant(lastShareVariant);
    return buildShareText(lastShareVariant, {
      elapsedSeconds: getCompletionTime?.() ?? null,
      url: shareableUrl(location),
    });
  }

  $('#share-x').addEventListener('click', () => {
    const intent = new URL('https://twitter.com/intent/tweet');
    intent.searchParams.set('text', achievementText());
    window.open(intent.toString(), '_blank', 'noopener,noreferrer');
  });
  $('#copy-achievement').addEventListener('click', async () => {
    await copyText(achievementText());
    $('#copy-achievement').textContent = 'Copied';
  });

  function openAchievement() {
    closeCard();
    collection.hidden = true;
    install.hidden = true;
    $('#copy-achievement').textContent = 'Copy message';
    achievement.hidden = false;
    syncClaim();
    $('#share-x').focus();
  }

  $('#copy').addEventListener('click', async () => {
    await copyText($('#command').textContent);
    $('#copy').textContent = 'Copied';
  });

  // Plugin setup panel: one-time plugin install, then the per-cat command.
  const install = $('#install');
  function openInstall(cat = cardCat) {
    $('#pick-command').textContent = `$weird-cats ${cat ? cat.data.slug : 'lucky'}`;
    install.querySelectorAll('[data-copy]').forEach((b) => { b.textContent = 'Copy'; });
    collection.hidden = true;
    install.hidden = false;
  }
  $('#open-install').addEventListener('click', () => openInstall(null));
  document.querySelectorAll('[data-open-install]').forEach((b) => b.addEventListener('click', () => openInstall()));
  $('#close-install').addEventListener('click', () => { install.hidden = true; });
  install.querySelectorAll('[data-copy]').forEach((button) => button.addEventListener('click', async () => {
    await copyText(document.getElementById(button.dataset.copy).textContent);
    button.textContent = 'Copied';
  }));

  function spriteFrame(row, col) {
    cardSprite.style.backgroundPosition = `${-col * CELL_W}px ${-row * CELL_H}px`;
  }

  function playCardState(state) {
    clearInterval(cardTimer);
    document.querySelectorAll('#card-states button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.state === state)));
    if (state === 'idle') {
      let i = 0;
      const wave = ROWS.wave;
      cardTimer = setInterval(() => {
        if (i < wave.frames) spriteFrame(wave.row, i++);
        else { clearInterval(cardTimer); spriteFrame(NEUTRAL.row, NEUTRAL.col); }
      }, DRAWN_HEAD_TURN_NUMBERS.has(cardCat?.data.number) ? Math.round(wave.ms * 1.25) : wave.ms);
      spriteFrame(wave.row, 0);
      return;
    }
    const anim = ROWS[state];
    let i = 0;
    spriteFrame(anim.row, 0);
    cardTimer = setInterval(() => spriteFrame(anim.row, (i = (i + 1) % anim.frames)), anim.ms);
  }

  function openCard(cat) {
    if (!collection.hidden && window.matchMedia('(max-width: 820px)').matches) { closeCard(); return; }
    cardCat = cat;
    const district = world.districts.find((d) => d.key === cat.district);
    $('#card-kicker').textContent = `${district ? district.name.toUpperCase() : 'DISTRICT'} · ${String(cat.data.number).padStart(2, '0')} / ${cats.length}`;
    $('#card-name').textContent = cat.data.name;
    $('#card-copy').textContent = cat.data.bio || 'A companion that keeps you company while you work, waits for your call and celebrates when an answer is ready.';
    $('#command').textContent = `$weird-cats ${cat.data.slug}`;
    $('#copy').textContent = 'Copy command';
    $('#play-as span').textContent = cat.data.name;
    const [r, g, b] = cat.aura;
    card.style.setProperty('--aura', `rgb(${r | 0}, ${g | 0}, ${b | 0})`);
    cardSprite.style.backgroundImage = `url('${atlasUrl(cat.data.asset)}')`;
    card.hidden = false;
    playCardState(cat.state || 'idle');
  }

  function closeCard() {
    clearInterval(cardTimer);
    card.hidden = true;
    cardCat = null;
  }

  const rows = new Map();
  // Mark newly found cats without rebuilding the list (keeps the scroll position).
  function refreshCollection() {
    if (collection.hidden) return;
    for (const [cat, button] of rows) {
      const met = isMet(cat);
      if (button.dataset.met === String(met)) continue;
      button.dataset.met = String(met);
      button.querySelector('.seen').textContent = met ? 'found' : 'go there';
    }
  }

  function renderCollection() {
    rows.clear();
    list.replaceChildren();
    if (cats.every(isMet)) {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.className = 'achievement-row';
      button.type = 'button';
      button.textContent = '✦ District complete · View your card';
      button.addEventListener('click', openAchievement);
      item.append(button);
      list.append(item);
    }
    const you = cats.find(isExplorer);
    if (you) {
      const heading = document.createElement('li');
      heading.className = 'group';
      heading.textContent = `You are ${you.data.name}`;
      list.append(heading);
    }
    for (const district of world.districts) {
      const heading = document.createElement('li');
      heading.className = 'group';
      heading.textContent = `${district.num} · ${district.name}`;
      list.append(heading);
      for (const cat of cats.filter((c) => c.district === district.key && !isExplorer(c))) {
        const item = document.createElement('li');
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'row';
        button.dataset.met = String(isMet(cat));
        button.innerHTML = `<span class="thumb" style="background-image:url('${cat.thumb}')"></span><span class="num">${String(cat.data.number).padStart(2, '0')}</span><span class="name"></span><span class="seen">${isMet(cat) ? 'found' : 'go there'}</span>`;
        button.querySelector('.name').textContent = cat.data.name;
        // The list stays open so you can hop from cat to cat.
        // Picking another cat closes the previous cat's card first.
        button.addEventListener('click', () => { closeCard(); onTravel(cat); });
        rows.set(cat, button);
        item.append(button);
        list.append(item);
      }
    }
  }

  return {
    openCard,
    openAchievement,
    celebrate,
    closeAll() {
      closeCard();
      collection.hidden = true;
      install.hidden = true;
      achievement.hidden = true;
      syncClaim();
    },
    setExplorer(cat) {
      $('#you-name').textContent = cat.data.name;
    },
    setProgress(n, total) {
      progress.textContent = `${n}/${total}`;
      refreshCollection();
      const objective = $('#mission-objective');
      objective.textContent = n === total ? 'MISSION COMPLETE · GET YOUR CARD' : 'MISSION · FIND ALL 25 CATS';
      complete = n === total;
      syncClaim();
      objective.classList.toggle('is-complete', n === total);
      progressChip.classList.toggle('is-complete', n === total);
      progressChip.tabIndex = n === total ? 0 : -1;
      if (n === total) {
        progressChip.setAttribute('role', 'button');
        progressChip.setAttribute('aria-label', 'All cats found. View completion card');
      } else {
        progressChip.removeAttribute('role');
        progressChip.removeAttribute('aria-label');
      }
    },
    setMode(mode) {
      document.body.dataset.mode = mode;
      $('#overview').setAttribute('aria-pressed', String(mode === 'overview'));
    },
    showDistrict(district) {
      const mission = firstDistrictBanner;
      firstDistrictBanner = false;
      banner.classList.toggle('is-mission', mission);
      banner.querySelector('.num').textContent = mission ? 'MISSION 01' : district.num;
      banner.querySelector('.name').textContent = mission ? 'Find all 25 Codex Pets' : district.name;
      banner.querySelector('.sub').textContent = mission ? 'Explore the map and meet every Weird Cat' : district.subtitle;
      banner.classList.remove('is-visible');
      void banner.offsetWidth;
      banner.classList.add('is-visible');
      clearTimeout(bannerTimer);
      bannerTimer = setTimeout(() => banner.classList.remove('is-visible'), mission ? 3800 : 2600);
    },
    showTag(cat, sx, sy, talkable) {
      tag.hidden = false;
      tag.querySelector('.name').textContent = cat.data.name;
      tag.querySelector('.hint').textContent = talkable ? 'E · talk' : isMet(cat) ? 'click' : 'new';
      tag.style.transform = `translate(${Math.round(sx)}px, ${Math.round(sy)}px) translate(-50%, -100%)`;
    },
    hideTag() {
      tag.hidden = true;
    },
    flash(midpoint) {
      fade.classList.add('is-on');
      setTimeout(() => {
        midpoint();
        fade.classList.remove('is-on');
      }, 260);
    },
  };
}
