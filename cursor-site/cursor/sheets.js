// GPT sprite sheets for the launch cats (Beanie, Rusty, Glitch).
// Wraps WCRig so the rest of the page keeps working: sample()/mix() tag the pose with its clip and time,
// and renderer().draw() paints the matching sheet frame instead of the rig when the cat has a sheet.
(function () {
  const R = window.WCRig;
  const K = 2.5;                                   // sheet px per rig px
  const CW = Math.round(R.PW * K), CH = Math.round(R.PH * K);
  const AXR = R.GX * K, AYR = R.GY * K;
  const CS = document.currentScript;
  const BASE = (CS && CS.dataset.art) || (CS && CS.src ? new URL('art/', CS.src).href : 'art/');
  const S = { pack: null, img: {} };
  // phones get a half-size pack: iPhone Safari runs out of image memory with the full sheets of three cats
  const MOBILE = (window.matchMedia && matchMedia('(pointer: coarse)').matches) || innerWidth < 700;
  const MAP = { loading: 'sit', stretch: 'wakeUp', rightPaw: 'leftPaw' };
  fetch(BASE + (MOBILE ? 'pack-m.json?v=4' : 'pack.json?v=4')).then(r => r.json()).then(p => {
    S.pack = p;
    // sheets come in parts of a few rows: iPhone Safari shrinks very large images when it decodes them
    for (const c of p.cats) {
      const files = c.parts || [c.sheet], ims = []; let left = files.length;
      files.forEach((f, i) => { const im = new Image(); im.onload = () => { ims[i] = im; if (--left === 0) { S.img[c.id] = ims; dispatchEvent(new Event('wcsheets')); } }; im.src = BASE + f; });
    }
  }).catch(() => {});

  const sample0 = R.sample, mix0 = R.mix;
  const tag = (p, clip, t) => { Object.defineProperty(p, '_clip', { value: clip, enumerable: false, writable: true, configurable: true }); Object.defineProperty(p, '_t', { value: t, enumerable: false, writable: true, configurable: true }); return p; };
  R.sample = function (clip, t) { return tag(sample0(clip, t), clip, t); };
  R.mix = function (a, b, k) { const s = k < 0.5 ? a : b; return tag(mix0(a, b, k), s._clip, s._t); };
  R.hasSheet = skin => !!S.img[skin];

  function dirIndex(yaw) {
    let best = 0, bd = 9;
    R.DIRS.forEach(([, y], i) => { const d = Math.abs(Math.atan2(Math.sin(yaw - y), Math.cos(yaw - y))); if (d < bd) { bd = d; best = i; } });
    return best;
  }
  const renderer0 = R.renderer;
  R.renderer = function () {
    const rig = renderer0();
    const out = document.createElement('canvas'); out.width = CW; out.height = CH; out._k = K;
    const g = out.getContext('2d');
    function draw(pose, skin, dir, opt) {
      const im = S.img[skin], P = S.pack;
      if (!im || !P || !pose || !pose._clip) return rig.draw(pose, skin, dir, opt);
      let name = MAP[pose._clip] || pose._clip;
      if (name === R.SIG[skin]) name = 'signature';
      const cl = P.clips[name] || P.clips.idle;
      const C = R.C[pose._clip] || R.C.idle, dur = C.dur || 1, n = cl.frames;
      let f = Math.floor((pose._t / dur) * n + 1e-6);
      f = C.loop || cl.loop ? ((f % n) + n) % n : Math.max(0, Math.min(n - 1, f));
      const di = dirIndex(dir);
      let row = cl.row, flip = false;
      if (cl.dirs === 8) row += di; else flip = di >= 5;           // NW, W, SW face left
      if (pose._clip === 'rightPaw') flip = !flip;
      const fw = P.frameW, fh = P.frameH, [ax, ay] = P.anchor;
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH);
      g.imageSmoothingEnabled = false;
      if (flip) { g.translate(CW, 0); g.scale(-1, 1); }
      const pr = P.partRows && im.length > 1 ? P.partRows : 1e9, part = im[Math.floor(row / pr)] || im[0];
      const sc = P.scale || 1;
      g.imageSmoothingEnabled = sc > 1;
      g.drawImage(part, f * fw, (row % pr) * fh, fw, fh, Math.round(AXR - ax * sc), Math.round(AYR - ay * sc), fw * sc, fh * sc);
      g.setTransform(1, 0, 0, 1, 0, 0);
      if (pose.fx && pose.fx.spinner) {          // non-blocking "loading" spinner above the head
        const t = pose.fx.t || 0, cx = CW / 2, cy = AYR - 150;
        for (let i = 0; i < 8; i++) { const a = t * 6 + i * Math.PI / 4; g.fillStyle = `rgba(30,30,30,${0.25 + 0.75 * i / 8})`; g.fillRect(Math.round(cx + Math.cos(a) * 12) - 3, Math.round(cy + Math.sin(a) * 12) - 3, 6, 6); }
      }
      return { canvas: out, model: { bones: [] } };
    }
    return { draw };
  };
})();
