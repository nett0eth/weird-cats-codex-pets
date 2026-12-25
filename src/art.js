/* Art loader. The cat's brain (cat.js) only talks to this small interface, so the art can be
   swapped without touching the app:

     art.W, art.H        frame size in art pixels
     art.base            extra scale so every art pack starts at a similar cat size
     art.GX, art.GY      the cat's feet inside the frame (anchor)
     art.dur(clip)       clip length in seconds
     art.loop(clip)      true if the clip repeats
     art.has(clip)       false if this art has no such clip
     art.yawFor(dx, dy)  facing angle for a screen direction
     art.draw(cat, clip, t, yaw) -> canvas of W x H

   src/art/pack.json picks the engine:
     "rig"   : art/rig.js draws the cat from a skeleton (window.WCRig)
     "sheet" : PNG sprite sheets, one per cat. See SHEETS.md. */
window.loadArt = async function loadArt(pack) {
  const script = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); });
  const ELEV = 24 * Math.PI / 180, SE = Math.sin(ELEV);
  const yawFor = (dx, dy) => Math.atan2(dx, dy / SE);

  if (pack.engine === 'rig') {
    await script('art/' + (pack.script || 'rig.js'));
    const R = window.WCRig, rr = R.renderer();
    let from = null, cur = null, last = null, blend = 1;
    return {
      pack, base: pack.baseScale || 1, W: R.PW, H: R.PH, GX: R.GX, GY: R.GY, yawFor: R.yawFor,
      dur: c => R.C[c].dur, loop: c => !!R.C[c].loop, has: c => !!R.C[c],
      draw(cat, clip, t, yaw, dt = 16) {
        if (clip !== last) { from = cur; blend = from ? 0 : 1; last = clip; }
        let p = R.sample(clip, R.C[clip].loop ? t : Math.min(t, R.C[clip].dur));
        if (blend < 1 && from) { blend = Math.min(1, blend + dt / 200); p = R.mix(from, p, blend); }
        p.fx.loud = 0.6; cur = p;
        return rr.draw(p, cat, yaw).canvas;
      },
    };
  }

  if (pack.engine === 'sheet') {
    // directions in the order rows are stacked when a clip has 8 of them
    const DIR8 = [0, Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4, Math.PI, -3 * Math.PI / 4, -Math.PI / 2, -Math.PI / 4];
    const img = {};
    await Promise.all(pack.cats.map(c => new Promise((ok, no) => { const i = new Image(); i.onload = () => { img[c.id] = i; ok(); }; i.onerror = no; i.src = 'art/' + c.sheet; })));
    const { frameW: W, frameH: H, anchor: [GX, GY], clips } = pack;
    const out = document.createElement('canvas'); out.width = W; out.height = H;
    const g = out.getContext('2d'); g.imageSmoothingEnabled = false;
    const dur = c => clips[c].frames / clips[c].fps;
    return {
      pack, base: pack.baseScale || 1, W, H, GX, GY, yawFor,
      dur, loop: c => !!clips[c].loop, has: c => !!clips[c],
      draw(cat, clip, t, yaw) {
        const C = clips[clip] || clips.idle, n = C.frames;
        let f = Math.floor(t * C.fps); f = C.loop ? ((f % n) + n) % n : Math.min(n - 1, Math.max(0, f));
        let row = C.row, flip = false;
        const dirs = C.dirs || 2;
        if (dirs === 8) {
          let best = 0, bd = 9;
          DIR8.forEach((a, i) => { const d = Math.abs(Math.atan2(Math.sin(yaw - a), Math.cos(yaw - a))); if (d < bd) { bd = d; best = i; } });
          row += best;
        } else if (dirs === 2) {
          // sheet faces right; mirror it when the cat walks left
          flip = Math.sin(yaw) < 0;
        }
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
        if (flip) g.setTransform(-1, 0, 0, 1, W, 0);
        g.drawImage(img[cat] || img[pack.cats[0].id], f * W, row * H, W, H, 0, 0, W, H);
        return out;
      },
    };
  }
  throw new Error('unknown art engine ' + pack.engine);
};
