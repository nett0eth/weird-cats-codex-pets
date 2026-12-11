// Plushifier sound: everything is synthesized with Web Audio (no samples, no licences).
// sfx.intake(n)  pixels pour into the funnel     sfx.lever()  lever clack
// sfx.motor(ms)  machine spins up, hums, winds down (returns stop())
// sfx.tick(i)    one indicator light blip        sfx.ding()   finish bell
// sfx.popOut()   felt plush pops out of the chute
window.sfx = (() => {
  let ctx = null, master = null, muted = false;
  try { muted = localStorage.getItem('plush-muted') === '1'; } catch {}
  function ensure() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
      ctx = new AC(); master = ctx.createGain(); master.gain.value = muted ? 0 : 0.55;
      const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4;
      master.connect(comp).connect(ctx.destination);
    }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  const now = () => ctx.currentTime;
  function env(g, t, a, peak, d, end = 0.0001) {
    g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(end, t + a + d);
  }
  function tone(type, f0, f1, t, dur, peak, dest = master) {
    const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type;
    o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    env(g, t, 0.005, peak, dur); o.connect(g).connect(dest); o.start(t); o.stop(t + dur + 0.05); return o;
  }
  let noiseBuf = null;
  function noise(t, dur, peak, filterType, f0, f1, q = 1) {
    if (!noiseBuf) { noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const s = ctx.createBufferSource(); s.buffer = noiseBuf; s.loop = true;
    const f = ctx.createBiquadFilter(); f.type = filterType; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
    const g = ctx.createGain(); env(g, t, 0.01, peak, dur); s.connect(f).connect(g).connect(master); s.start(t); s.stop(t + dur + 0.05);
  }
  return {
    get muted() { return muted; },
    setMuted(m) { muted = m; try { localStorage.setItem('plush-muted', m ? '1' : '0'); } catch {} if (master) master.gain.setTargetAtTime(m ? 0 : 0.55, now(), 0.05); },
    unlock() { ensure(); },
    intake(n = 14) {                      // coin-like 8-bit blips falling into the funnel, pitch dropping as they go down
      if (!ensure() || muted) return; const t0 = now();
      for (let i = 0; i < n; i++) {
        const t = t0 + i * 0.045 + Math.random() * 0.02, f = 1400 - i * 55 + Math.random() * 120;
        tone('square', f, f * 0.7, t, 0.06, 0.06);
      }
      noise(t0 + n * 0.045, 0.25, 0.08, 'bandpass', 900, 250, 2);   // soft whoosh down the funnel
    },
    lever() {                              // felt-damped clack
      if (!ensure() || muted) return; const t = now();
      tone('triangle', 210, 90, t, 0.09, 0.35); noise(t, 0.05, 0.25, 'lowpass', 2500, 600);
    },
    motor(ms = 2500) {                    // spin-up, hum with a wobble, wind-down
      if (!ensure() || muted) return () => {};
      const t = now(), T = ms / 1000, out = ctx.createGain(); out.gain.value = 0; out.connect(master);
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 700; lp.connect(out);
      const a = ctx.createOscillator(), b = ctx.createOscillator(); a.type = 'sawtooth'; b.type = 'square';
      a.frequency.setValueAtTime(38, t); a.frequency.exponentialRampToValueAtTime(92, t + 0.7); a.frequency.setValueAtTime(92, t + T - 0.4); a.frequency.exponentialRampToValueAtTime(40, t + T);
      b.frequency.setValueAtTime(76, t); b.frequency.exponentialRampToValueAtTime(185, t + 0.7); b.frequency.setValueAtTime(185, t + T - 0.4); b.frequency.exponentialRampToValueAtTime(80, t + T);
      const wob = ctx.createOscillator(), wg = ctx.createGain(); wob.frequency.value = 7; wg.gain.value = 4; wob.connect(wg); wg.connect(a.frequency); wg.connect(b.frequency);
      const bg = ctx.createGain(); bg.gain.value = 0.35; a.connect(lp); b.connect(bg).connect(lp);
      out.gain.setValueAtTime(0.0001, t); out.gain.exponentialRampToValueAtTime(0.22, t + 0.5); out.gain.setValueAtTime(0.22, t + T - 0.35); out.gain.exponentialRampToValueAtTime(0.0001, t + T);
      [a, b, wob].forEach(o => { o.start(t); o.stop(t + T + 0.05); });
      noise(t, 0.6, 0.05, 'highpass', 3000, 6000);                  // air rush as it spins up
      return () => { try { out.gain.cancelScheduledValues(now()); out.gain.setTargetAtTime(0.0001, now(), 0.08); } catch {} };
    },
    tick(i = 0) {                          // indicator light blip, one pitch per light
      if (!ensure() || muted) return; tone('square', [880, 1175, 1480][i % 3], [880, 1175, 1480][i % 3], now(), 0.05, 0.05);
    },
    ding() {                               // small bell: two detuned partials + a bright strike
      if (!ensure() || muted) return; const t = now();
      [[1318.5, 0.22, 1.4], [2637, 0.08, 0.9], [3951, 0.04, 0.5], [1325, 0.12, 1.2]].forEach(([f, p, d]) => tone('sine', f, f, t, d, p));
    },
    tada() {                               // confetti pop + a bright rising arpeggio
      if (!ensure() || muted) return; const t = now();
      noise(t, 0.12, 0.28, 'highpass', 1200, 5000); noise(t + 0.02, 0.35, 0.1, 'bandpass', 5000, 2500, 3);
      [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((f, i) => { tone('square', f, f, t + 0.05 + i * 0.06, 0.16, 0.045); tone('triangle', f * 2, f * 2, t + 0.05 + i * 0.06, 0.22, 0.03); });
    },
    popOut() {                             // soft felt puff + a springy boing as the plush lands
      if (!ensure() || muted) return; const t = now();
      noise(t, 0.18, 0.22, 'lowpass', 1800, 300);
      const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine';
      o.frequency.setValueAtTime(180, t + 0.12); o.frequency.exponentialRampToValueAtTime(520, t + 0.22); o.frequency.exponentialRampToValueAtTime(260, t + 0.5);
      const vib = ctx.createOscillator(), vg = ctx.createGain(); vib.frequency.value = 16; vg.gain.value = 30; vib.connect(vg).connect(o.frequency);
      env(g, t + 0.12, 0.01, 0.3, 0.45); o.connect(g).connect(master); [o, vib].forEach(x => { x.start(t + 0.12); x.stop(t + 0.7); });
      tone('square', 1568, 2093, t + 0.4, 0.08, 0.04); tone('square', 2093, 2637, t + 0.48, 0.1, 0.035);   // tiny sparkle
    },
  };
})();
