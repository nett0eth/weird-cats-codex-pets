// Tiny 8-bit UI blips for the v2 character select (Web Audio, no samples).
// Separate from machine/sfx.js: it has its own AudioContext but follows the same mute
// switch (window.sfx.muted), and it only makes sound after the first click or key press.
// uiSfx.step()     roster cursor step (+6 dB over music.move)    uiSfx.pick()   select chord + thump (+6 dB over music.confirm)
// uiSfx.hover()    soft tick on hover (+6 dB)                    uiSfx.move() / uiSfx.confirm()   the older, quieter pair
// uiSfx.open() / uiSfx.close()   menu
window.uiSfx = (() => {
  let ctx = null, out = null, armed = false;
  const arm = () => { armed = true; };
  addEventListener('pointerdown', arm, { capture: true, passive: true });
  addEventListener('keydown', arm, { capture: true });
  const muted = () => !!(window.sfx && window.sfx.muted);
  function ensure() {
    if (!armed) return null;
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
      ctx = new AC(); out = ctx.createGain(); out.gain.value = 0.5;
      out.connect(ctx.destination);
    }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  function blip(type, f0, f1, dur, peak, delay = 0) {
    const t = ctx.currentTime + delay, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(out); o.start(t); o.stop(t + dur + 0.03);
  }
  const play = fn => { if (muted() || !ensure()) return; try { fn(); } catch {} };
  // The roster sounds used to be music.move() / music.confirm() (through the music bus at 0.3, so about 0.03 peak for a step and
  // 0.1 for the confirm kick). These are the same voices at 2x the gain (+6 dB): a square + triangle step, a three-note chord with a kick.
  return {
    step: () => play(() => { blip('square', 1319, 1319, 0.04, 0.07); blip('triangle', 1047, 1047, 0.06, 0.07); }),
    pick: () => play(() => {
      [880, 1319, 1760].forEach((f, k) => blip('square', f, f, 0.18, 0.08, k * 0.04));
      blip('square', 150, 40, 0.12, 0.34);            // the kick
      blip('sawtooth', 55, 55, 0.35, 0.22);          // the bass under it
    }),
    hover: () => play(() => blip('triangle', 1568, 1568, 0.035, 0.07)),
    move: () => play(() => blip('square', 1046, 1046, 0.045, 0.06)),
    confirm: () => play(() => { blip('square', 784, 784, 0.055, 0.07); blip('square', 1175, 1175, 0.055, 0.07, 0.055); blip('square', 1568, 1568, 0.14, 0.07, 0.11); }),
    open: () => play(() => { blip('square', 523, 1046, 0.09, 0.06); }),
    close: () => play(() => { blip('square', 1046, 523, 0.09, 0.05); }),
  };
})();
