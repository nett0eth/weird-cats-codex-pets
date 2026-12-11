// Original 8-bit / chiptune loops for the Plushifier (Web Audio synthesis, no samples, no borrowed melodies).
// API: music.start() / stop() / toggle() / duck(on) / sync() / move() / confirm()   music.playing / music.enabled
//      music.tracks (array of names) / music.track (selected index) / music.setTrack(i) / music.next() / music.prev()
// Follows window.sfx.muted when present. Starts only after a user gesture (browser rule).
// Tracks: the owner's playlist (audio files, see FILE_TRACKS). Selection persists in localStorage 'plush-track-v2'.
window.music = (() => {
  const N = n => 440 * Math.pow(2, (n - 69) / 12);        // midi -> Hz
  const CUE = 2;                                          // UI cue loudness multiplier (move / confirm)

  // ---------- shared engine state ----------
  let ctx, out, mix, cueBus, noiseBuf, crushCurve, waves = {}, B = null;
  let timer = null, step = 0, nextT = 0, playing = false, ducked = false;
  let cur = 0, sel = 0, pending = null;   // default: the owner's playlist (file tracks are unshifted below); a stored choice still wins
  let want = true; try { want = localStorage.getItem('plush-music') !== '0'; } catch {}
  const muted = () => !!(window.sfx && window.sfx.muted);

  // ---------- helpers ----------
  const evMap = (events, len) => { const m = new Array(len).fill(null); for (const e of events) m[e[0]] = e; return m; };   // [step, midi, lenSteps, flag?]
  function pulse(duty) {                                   // true pulse-width waves (12.5 / 25 %) via PeriodicWave
    if (waves[duty]) return waves[duty];
    const n = 48, re = new Float32Array(n), im = new Float32Array(n);
    for (let k = 1; k < n; k++) { const a = 2 / (k * Math.PI) * Math.sin(k * Math.PI * duty); re[k] = a * Math.cos(k * Math.PI * duty); im[k] = a * Math.sin(k * Math.PI * duty); }
    return (waves[duty] = ctx.createPeriodicWave(re, im));
  }
  function buildGraph(c, isOffline) {
    ctx = c; waves = {}; B = null;
    out = ctx.createGain(); out.gain.value = 0;
    mix = ctx.createBiquadFilter(); mix.type = 'lowpass'; mix.frequency.value = 7000;
    const comp = ctx.createDynamicsCompressor();           // glue + safety limiter
    comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 8; comp.attack.value = 0.003; comp.release.value = 0.14;
    cueBus = ctx.createGain(); cueBus.gain.value = 1;
    cueBus.connect(mix); mix.connect(comp).connect(out).connect(ctx.destination);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate / 2, ctx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    crushCurve = new Float32Array(1024); for (let i = 0; i < 1024; i++) crushCurve[i] = Math.round((i / 511.5 - 1) * 7) / 7;   // ~3.5-bit staircase
  }
  function mkBus(idx) {                                    // per-track bus: dry, pad (low-pass + side-chain gain), delay send
    const T = TRACKS[idx], S = 60 / T.bpm / 4;
    const bus = ctx.createGain(); bus.gain.value = 0; bus.connect(mix);
    const padIn = ctx.createBiquadFilter(); padIn.type = 'lowpass'; padIn.frequency.value = T.padLP || 2400;
    const pump = ctx.createGain(); padIn.connect(pump).connect(bus);
    const send = ctx.createGain(), dly = ctx.createDelay(1), fb = ctx.createGain(), dlp = ctx.createBiquadFilter();
    dly.delayTime.value = (T.delaySteps || 3) * S; fb.gain.value = 0.36; dlp.type = 'lowpass'; dlp.frequency.value = 2800;
    send.connect(dly); dly.connect(dlp); dlp.connect(fb); fb.connect(dly); dlp.connect(bus);
    return { idx, bus, padIn, pump, send, dly, trim: T.trim || 1 };
  }
  const FILES = {};                                        // file tracks: one <audio> element each, routed through a gain into the output
  function fileNode(T) {
    if (FILES[T.file]) return FILES[T.file];
    const el = new Audio(T.file); el.loop = true; el.preload = 'auto'; el.crossOrigin = 'anonymous';
    const src = ctx.createMediaElementSource(el), g = ctx.createGain(); g.gain.value = 0; src.connect(g).connect(out);
    return (FILES[T.file] = { el, g });
  }
  // play() is refused without a user activation (touch pointerdown, autoplay rules): then we are not playing, so the next gesture retries
  function playEl(el) { el.play().catch(() => { if (B && B.file && B.file.el === el) { playing = false; clearInterval(timer); timer = null; } }); }
  function enterTrack(idx, t, fade) {                      // switch to a track at time t (bar boundary), with a quick crossfade
    const T = TRACKS[idx];
    if (B && B.file) { const f = B.file; f.g.gain.setTargetAtTime(0, t, 0.08); setTimeout(() => { if (!B || B.file !== f) f.el.pause(); }, 600); }
    if (T.file && !(ctx instanceof OfflineAudioContext)) {
      const f = fileNode(T); if (B && !B.file) { const o = B; o.bus.gain.setTargetAtTime(0, t, 0.035); setTimeout(() => { try { o.bus.disconnect(); o.dly.disconnect(); o.send.disconnect(); } catch {} }, 1500); }
      B = { idx, file: f, trim: T.trim || 1 }; cur = idx; step = 0;
      f.el.currentTime = fade ? f.el.currentTime : 0; playEl(f.el); f.g.gain.setTargetAtTime(B.trim, t, fade ? 0.08 : 0.01);
      return;
    }
    const old = B && !B.file ? B : null, nb = mkBus(idx); B = nb; cur = idx; step = 0;
    if (old && fade) {
      old.bus.gain.cancelScheduledValues(t); old.bus.gain.setTargetAtTime(0, t, 0.035);
      nb.bus.gain.setValueAtTime(0, t); nb.bus.gain.linearRampToValueAtTime(nb.trim, t + 0.02);
    } else nb.bus.gain.value = nb.trim;
    if (old) setTimeout(() => { try { old.bus.disconnect(); old.dly.disconnect(); old.send.disconnect(); } catch {} }, fade ? 1500 : 0);
  }
  function note(type, f, t, dur, vol, o) {
    if (typeof o === 'number') o = { det: o }; o = o || {};
    const osc = ctx.createOscillator(), g = ctx.createGain();
    if (typeof type === 'number') osc.setPeriodicWave(pulse(type)); else osc.type = type;
    osc.frequency.setValueAtTime(f, t); if (o.glide) osc.frequency.exponentialRampToValueAtTime(o.glide, t + dur);
    if (o.det) osc.detune.value = o.det;
    const atk = o.atk || 0.005;
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + atk);
    if (o.hold) g.gain.setValueAtTime(vol, Math.max(t + atk, t + dur - 0.05));
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let src = osc;
    if (o.crush) { const sh = ctx.createWaveShaper(); sh.curve = crushCurve; osc.connect(sh); src = sh; }
    src.connect(g); g.connect(o.to || B.bus);
    if (o.send) { const s = ctx.createGain(); s.gain.value = o.send; g.connect(s); s.connect(B.send); }
    let lfo;
    if (o.vib) { lfo = ctx.createOscillator(); const lg = ctx.createGain(); lfo.frequency.value = 5.2; lg.gain.value = o.vib; lfo.connect(lg).connect(osc.detune); lfo.start(t); lfo.stop(t + dur + 0.02); }
    osc.start(t); osc.stop(t + dur + 0.02);
  }
  function drum(kind, t, o) {
    o = o || {}; const to = o.to || B.bus, v = o.v == null ? 1 : o.v;
    if (kind === 'kick') {
      const osc = ctx.createOscillator(), g = ctx.createGain(); osc.type = 'square';
      osc.frequency.setValueAtTime(150, t); osc.frequency.exponentialRampToValueAtTime(40, t + 0.09);
      g.gain.setValueAtTime(0.35 * v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.12); osc.connect(g).connect(to); osc.start(t); osc.stop(t + 0.14); return;
    }
    const s = ctx.createBufferSource(); s.buffer = noiseBuf; const f = ctx.createBiquadFilter(), g = ctx.createGain();
    let dur, vol, ft = 'bandpass', fq = 1400;
    if (kind === 'hat') { ft = 'highpass'; fq = 7500; dur = 0.03; vol = 0.05; }
    else if (kind === 'ohat') { ft = 'highpass'; fq = 7000; dur = 0.11; vol = 0.045; }
    else if (kind === 'crash') { ft = 'highpass'; fq = 5000; dur = 0.45; vol = 0.05; }
    else if (kind === 'gsnare') { fq = 1900; dur = 0.15; vol = 0.13; }          // gated-reverb snare: held, then cut
    else { dur = 0.12; vol = 0.16; }                                            // snare
    if (o.f) fq = o.f; if (o.dur) dur = o.dur;
    f.type = ft; f.frequency.value = fq; if (ft === 'bandpass') f.Q.value = 0.9; vol *= v;
    if (kind === 'gsnare') { g.gain.setValueAtTime(vol, t); g.gain.setValueAtTime(vol * 0.55, t + dur * 0.55); g.gain.linearRampToValueAtTime(0.0001, t + dur); }
    else { g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); }
    s.connect(f).connect(g).connect(to); s.start(t); s.stop(t + dur + 0.02);
    if (kind === 'snare' || kind === 'gsnare') {                                // short tonal body so it punches without harshness
      const b = ctx.createOscillator(), bg = ctx.createGain(); b.type = 'triangle'; b.frequency.setValueAtTime(220, t); b.frequency.exponentialRampToValueAtTime(130, t + 0.07);
      bg.gain.setValueAtTime(0.09 * v, t); bg.gain.exponentialRampToValueAtTime(0.0001, t + 0.08); b.connect(bg).connect(to); b.start(t); b.stop(t + 0.1);
    }
  }
  function bass(f, t, dur, cutoff, vol, type, to) {          // saw/pulse bass through a resonant low-pass
    const osc = ctx.createOscillator(), f1 = ctx.createBiquadFilter(), g = ctx.createGain(); osc.type = type || 'sawtooth'; osc.frequency.value = f;
    f1.type = 'lowpass'; f1.Q.value = 7; f1.frequency.setValueAtTime(cutoff, t); f1.frequency.exponentialRampToValueAtTime(140, t + dur);
    vol = vol || 0.2;
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(f1).connect(g).connect(to || B.bus); osc.start(t); osc.stop(t + dur + 0.02);
  }

  // ---------- tracks ----------
  // Each track: { name, bpm, bars, trim, play(i, t, S, abs) } ; i = 16th-note index inside the loop, t = time, S = 16th length (s)
  const TRACKS = [];

  // 0 --- Night Drive: moody A minor, Am F Dm E (the original loop, unchanged) ---
  {
    const LEAD = [
      69, 0, 0, 0, 0, 0, 72, 0,   0, 0, 71, 0, 69, 0, 0, 0,
      65, 0, 0, 0, 0, 0, 69, 0,   0, 0, 67, 0, 0, 0, 0, 0,
      62, 0, 0, 0, 0, 0, 65, 0,   0, 0, 69, 0, 72, 0, 0, 0,
      71, 0, 0, 0, 0, 0, 0, 0,    68, 0, 0, 0, 64, 0, 0, 0,
    ];
    const ROOTS = [33, 29, 26, 28], CHORDS = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]];
    const BASS = [1,0,1,1, 0,1,1,0, 1,0,1,1, 0,1,0,1];
    const KICK = [1,0,0,0, 1,0,0,0, 1,0,0,0, 1,0,0,0], SNARE = [0,0,0,0, 1,0,0,0, 0,0,0,0, 1,0,0,0], HAT = [0,0,1,0, 0,0,1,0, 0,0,1,0, 0,0,1,1];
    TRACKS.push({ name: 'Night Drive', bpm: 112, bars: 4, trim: 1, play(i, t, S, abs) {
      const bar = i >> 4, s16 = i & 15, loop = Math.floor(abs / 64);
      const sweep = 380 + 900 * (0.5 - 0.5 * Math.cos((abs % 128) / 128 * Math.PI * 2));   // slow filter breathing over 2 loops
      if (BASS[s16]) bass(N(ROOTS[bar] + (s16 % 8 === 7 ? 12 : 0)), t, S * 0.95, sweep, 0.2);
      const ch = CHORDS[bar]; note('square', N(ch[s16 % 3] + (s16 % 6 === 5 ? 12 : 0)), t, S * 0.6, 0.018, 7);
      if (LEAD[i] && loop % 2 === 1) { note('square', N(LEAD[i]), t, S * 5, 0.035, 9); note('triangle', N(LEAD[i] - 12), t, S * 5, 0.05); }
      if (KICK[s16]) drum('kick', t); if (SNARE[s16]) drum('snare', t); if (HAT[s16]) drum('hat', t);
    } });
  }

  // 1 --- Arcade Select: 130 BPM E minor fighting-game select. Pulse lead call (bars 0-1, 4-5) / response (2-3, 6-7), octave bass. ---
  {
    const ROOT = [40, 40, 36, 38, 40, 40, 36, 35];                       // Em Em C D | Em Em C B
    const CH = [[64, 67, 71], [64, 67, 71], [60, 64, 67], [62, 66, 69], [64, 67, 71], [64, 67, 71], [60, 64, 67], [59, 63, 66]];
    const LEAD = evMap([
      [0,76,3],[3,79,1],[4,83,4],[8,81,2],[10,79,2],[12,76,4],                              // call
      [16,74,3],[19,76,1],[20,79,2],[22,76,2],[24,71,4],[28,74,2],[30,76,2],
      [32,72,2],[34,76,2],[36,79,4],[40,76,2],[42,72,2],[44,67,4],                          // response
      [48,74,2],[50,78,2],[52,81,4],[56,78,2],[58,74,2],[60,69,4],
      [64,83,3],[67,84,1],[68,83,2],[70,79,2],[72,76,3],[75,79,1],[76,83,4],                // call, higher
      [80,86,3],[83,83,1],[84,81,2],[86,79,2],[88,76,4],[92,79,2],[94,81,2],
      [96,84,2],[98,79,2],[100,76,4],[104,79,2],[106,84,2],[108,88,4],                      // response, resolves over B
      [112,87,2],[114,83,2],[116,78,4],[120,78,2],[122,83,2],[124,87,3],
    ], 128);
    const BASS = [1,0,2,1, 1,0,2,0, 1,0,2,1, 1,0,2,0];
    const KICK = [1,0,0,0, 1,0,0,0, 1,0,0,1, 1,0,0,0];
    TRACKS.push({ name: 'Arcade Select', bpm: 130, bars: 8, trim: 0.85, play(i, t, S) {
      const bar = i >> 4, s = i & 15, call = bar < 2 || (bar > 3 && bar < 6);
      if (BASS[s]) bass(N(ROOT[bar] + (BASS[s] === 2 ? 12 : 0)), t, S * 0.9, 1500, 0.17);
      const ch = CH[bar]; note(0.125, N(ch[s % 3] + (s % 6 === 5 ? 12 : 0)), t, S * 0.5, 0.012);
      const e = LEAD[i];
      if (e) {
        note(call ? 0.25 : 0.125, N(e[1]), t, e[2] * S * 0.96, call ? 0.05 : 0.042, { hold: true, det: 6 });
        note('triangle', N(e[1] - 12), t, e[2] * S * 0.96, 0.05, { hold: true });
      }
      if (KICK[s] || (s === 10 && bar % 2 === 1)) drum('kick', t, { v: 0.9 });
      const fillBar = bar === 3 || bar === 7;
      if (s === 4 || s === 12) { if (!(fillBar && s === 12)) drum('snare', t); }
      if (fillBar && s >= 12) drum('snare', t, { v: 0.45 + 0.18 * (s - 12), f: 1500 + 250 * (s - 12), dur: 0.08 });
      if (bar === 7 && s === 10) drum('snare', t, { v: 0.5, dur: 0.08 });
      drum(s % 4 === 2 ? 'ohat' : 'hat', t, { v: s % 4 === 2 ? 0.8 : s % 2 ? 0.4 : 0.6 });
      if (s === 0 && (bar === 0 || bar === 4)) drum('crash', t, { v: 0.8 });
    } });
  }

  // 2 --- Neo City: 104 BPM D minor synthwave-chiptune. Minor-7th arps, side-chain-pumped pads, gated snare, delayed lead (bars 4-7). ---
  {
    const CH = [[62, 65, 69, 72], [65, 69, 70, 74], [65, 67, 70, 74], [64, 67, 69, 73]];   // Dm7 Bbmaj7 Gm7 A7
    const ROOT = [38, 34, 31, 33], ARP = [0,1,2,3, 3,2,1,0, 0,1,2,3, 3,2,1,2];
    const LEAD = evMap([
      [64,77,3],[67,76,1],[68,74,4],[72,77,2],[74,81,2],[76,79,2],[78,77,2],
      [80,77,4],[84,74,2],[86,77,2],[88,81,6],[94,79,2],
      [96,74,3],[99,70,1],[100,74,4],[104,77,2],[106,79,2],[108,77,4],
      [112,76,3],[115,72,1],[116,69,4],[120,73,2],[122,76,2],[124,81,4],
    ], 128);
    TRACKS.push({ name: 'Neo City', bpm: 104, bars: 8, trim: 0.91, delaySteps: 3, padLP: 2200, play(i, t, S) {
      const bar = i >> 4, s = i & 15, b4 = bar & 3, ch = CH[b4];
      if (s === 0) for (const n of ch) {                                                    // pads, side-chained to the kick
        note('sawtooth', N(n - 12), t, S * 16, 0.016, { hold: true, atk: 0.05, det: 9, to: B.padIn });
        note('sawtooth', N(n - 12), t, S * 16, 0.016, { hold: true, atk: 0.05, det: -9, to: B.padIn });
      }
      if (s % 4 === 0) { B.pump.gain.setValueAtTime(0.2, t); B.pump.gain.linearRampToValueAtTime(1, t + S * 3.4); }
      note(0.25, N(ch[ARP[s]] + (s % 8 === 7 ? 12 : 0)), t, S * 0.85, 0.028, { send: 0.28 });
      if (s % 2 === 0) bass(N(ROOT[b4] + (s % 8 === 6 ? 12 : 0)), t, S * 1.8, 900, 0.18);
      const e = LEAD[i];
      if (e) {
        note(0.125, N(e[1]), t, e[2] * S * 0.97, 0.04, { hold: true, vib: 8, send: 0.42 });
        note('triangle', N(e[1] - 12), t, e[2] * S * 0.97, 0.05, { hold: true });
      }
      if (s % 4 === 0) drum('kick', t, { v: 0.85 });
      if (s === 4 || s === 12 || ((bar === 3 || bar === 7) && s === 14)) drum('gsnare', t);
      if (s % 4 === 2) drum('ohat', t, { v: 0.8 }); else if (s % 2) drum('hat', t, { v: 0.35 });
    } });
  }

  // 3 --- Glitch Boss: 144 BPM C minor, chromatic bass riff, noise-snare rolls, bit-crushed stuttering lead. ---
  {
    const X = null;
    const RIFF = [[0,0,X,0, 1,X,0,X, 0,0,X,3, 2,X,1,0], [0,0,X,0, 1,X,0,X, 6,X,5,X, 4,3,2,1]];   // chromatic, tritone drop
    const LEAD = evMap([
      [64,72,1],[65,72,1],[66,73,2],[68,72,2],[70,67,2],[72,72,1],[73,72,1],[74,73,2],[76,75,2],[78,74,2],
      [80,72,1],[81,72,1],[82,73,2],[84,72,2],[86,67,2],[88,68,4,1],[92,67,2],[94,66,2],
      [96,79,2,1],[98,78,2],[100,79,2],[102,75,2],[104,73,2],[106,72,2],[108,71,4,1],
      [112,72,8,1],
    ], 128);
    const KICK = [1,0,0,1, 0,0,1,0, 1,0,0,1, 0,0,1,0];
    TRACKS.push({ name: 'Glitch Boss', bpm: 144, bars: 8, trim: 0.95, play(i, t, S) {
      const bar = i >> 4, s = i & 15, r = RIFF[bar & 1][s];
      if (r != null) {
        const lastBarRoll = bar === 7 && s >= 8;
        if (!lastBarRoll) {
          bass(N(36 + r), t, S * 0.9, 1100, 0.17);
          note(0.125, N(48 + r), t, S * 0.6, 0.02, { crush: true });
        }
      }
      if (bar !== 7 || s < 8) {
        if (KICK[s]) drum('kick', t, { v: 0.9 });
        if (s === 4 || s === 12) drum('snare', t, { v: 0.95, f: 1600 });
      }
      if (bar === 3 && s >= 12) drum('snare', t, { v: 0.5 + 0.2 * (s - 12), f: 1500 + 300 * (s - 12), dur: 0.07 });      // mid-loop roll
      if (bar === 7 && s >= 8) {                                                                                         // closing roll
        const u = (s - 8) / 7; drum('snare', t, { v: 0.45 + 0.7 * u, f: 1400 + 1800 * u, dur: 0.07 });
        if (s >= 12) drum('snare', t + S / 2, { v: 0.5 + 0.7 * u, f: 1600 + 1800 * u, dur: 0.05 });
      }
      if (bar !== 7 || s < 8) {
        drum('hat', t, { v: s % 4 === 0 ? 0.7 : s % 2 === 0 ? 0.5 : 0.3 });
        if (bar % 2 === 1 && s >= 14) drum('hat', t + S / 2, { v: 0.4 });                                                 // ratchet
      }
      if ((s === 0 || s === 6 || s === 11) && bar % 2 === 0 && bar !== 7) {                                              // tense cluster stabs
        for (const n of [60, 61, 67]) note(0.25, N(n), t, 0.09, 0.012, { crush: true });
      }
      if (bar === 7 && s === 0) note('sawtooth', N(60), t, S * 16, 0.022, { glide: N(84), crush: true });                 // riser
      const e = LEAD[i];
      if (e) {
        const f = N(e[1]);
        if (e[3]) for (let k = 0; k < e[2] * 2; k++) note(0.125, f, t + k * S / 2, S / 2 * 0.55, 0.04 * (k % 2 ? 0.7 : 1), { crush: true });   // short-gate stutter
        else note(0.125, f, t, e[2] * S * 0.92, 0.04, { hold: true, crush: true });
      }
      if (s === 0 && (bar === 0 || bar === 4)) drum('crash', t, { v: 0.8 });
    } });
  }

  // 4 --- Low Battery: 90 BPM G minor lo-fi chip groove. Swung hats, soft triangle lead, tape-wobble pad, vinyl ticks. ---
  {
    const CH = [[58, 62, 65, 67], [58, 62, 63, 67], [58, 60, 63, 67], [60, 62, 66, 69]];   // Gm7 Ebmaj7 Cm7 D7
    const ROOT = [43, 39, 36, 38];
    const BASSEV = evMap([[0,0,3],[3,0,2],[6,7,2],[10,0,3],[13,12,2]], 16);
    const LEAD = evMap([
      [0,74,4],[6,77,2],[8,74,3],[12,70,4],
      [16,72,3],[19,70,1],[20,67,4],[26,70,2],[28,74,4],
      [32,75,3],[35,74,1],[36,72,4],[42,67,2],[44,70,4],
      [48,69,2],[50,72,2],[52,74,4],[58,78,2],[60,79,4],
      [64,77,4],[70,74,2],[72,72,4],[78,70,2],
      [80,75,4],[86,74,2],[88,70,4],[94,67,2],
      [96,72,3],[99,75,1],[100,79,4],[106,75,2],[108,72,4],
      [112,74,2],[114,78,2],[116,81,6],
    ], 128);
    TRACKS.push({ name: 'Low Battery', bpm: 90, bars: 8, trim: 0.45, delaySteps: 3, padLP: 1500, play(i, t, S) {
      const bar = i >> 4, s = i & 15, b4 = bar & 3, tt = t + (s & 1 ? S * 0.3 : 0);     // swing: late off-16ths
      if (s === 0) for (const n of CH[b4]) note('triangle', N(n), t, S * 15, 0.03, { hold: true, atk: 0.06, vib: 9, to: B.padIn });
      const be = BASSEV[s];
      if (be) note('triangle', N(ROOT[b4] + be[1]), tt, be[2] * S * 0.95, 0.17, { hold: true, atk: 0.008 });
      const e = LEAD[i];
      if (e) note('triangle', N(e[1]), tt, e[2] * S * 0.95, 0.1, { hold: true, atk: 0.012, vib: 10, send: 0.35 });
      if (s === 0 || s === 7 || s === 10) drum('kick', t, { v: s === 0 ? 0.85 : 0.65 });
      if (s === 4 || s === 12) drum('snare', t, { v: 0.8, f: 1100, dur: 0.14 });
      if ((bar === 3 || bar === 7) && s === 15) drum('snare', tt, { v: 0.3, f: 1100, dur: 0.08 });
      drum('hat', tt, { v: s % 4 === 0 ? 0.6 : s % 2 === 0 ? 0.45 : 0.28, f: 6500 });
      if (Math.random() < 0.07) drum('hat', t + Math.random() * S, { v: 0.35, f: 9000, dur: 0.012 });   // vinyl tick
    } });
  }

  // Owner's playlist (licensed audio files). Kevin MacLeod, CC BY 4.0: credit shown on the page.
  const BASE = (document.currentScript && document.currentScript.src) ? document.currentScript.src.replace(/[^/]*$/, '') : 'machine/v2/';
  const FILE_TRACKS = [
    { name: 'Itty Bitty 8 Bit', file: BASE + 'audio/itty-bitty-8-bit.mp3', credit: 'Itty Bitty 8 Bit, Kevin MacLeod (incompetech.com), CC BY 4.0', trim: 0.9 },
  ].map(t => ({ ...t, bpm: 120, bars: 1 }));
  // Only the owner's playlist plays: the synth tracks above stay in the file but are not offered.
  // Add the other picks here once their files are in audio/ (Operatic 3, Floating Also, Chopsticks).
  TRACKS.length = 0; TRACKS.push(...FILE_TRACKS); sel = cur = 0;
  const names = TRACKS.map(x => x.name);
  try { const v = parseInt(localStorage.getItem('plush-track-v2'), 10); if (v >= 0 && v < TRACKS.length) sel = cur = v; } catch {}

  // ---------- scheduler ----------
  function init() {
    if (ctx) return true;
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return false;
    buildGraph(new AC()); return true;
  }
  function schedule() {
    while (nextT < ctx.currentTime + 0.12) {
      if (pending !== null && step % 16 === 0) { enterTrack(pending, nextT, true); pending = null; }   // switch on the next bar line
      const T = TRACKS[cur], S = 60 / T.bpm / 4;
      if (T.play) T.play(step % (T.bars * 16), nextT, S, step);
      nextT += S; step++;
    }
  }
  function level() { return muted() || !want ? 0 : ducked ? 0.1 : 0.3; }
  function apply() { if (out) out.gain.setTargetAtTime(level(), ctx.currentTime, 0.15); }
  const cueOK = () => init() && !muted() && (ctx.state === 'suspended' && ctx.resume(), true);

  const api = {
    get playing() { return playing; },
    get enabled() { return want; },
    get tracks() { return names.slice(); },
    get track() { return sel; },
    get trackName() { return names[sel]; },
    get credits() { return TRACKS.filter(t => t.credit).map(t => t.credit); },
    start() {
      if (!init()) return; if (ctx.state !== 'running') ctx.resume().catch(() => {});   // suspended, or 'interrupted' on iOS
      if (!playing) {
        playing = true; nextT = ctx.currentTime + 0.05;
        if (pending !== null) { cur = pending; pending = null; step = 0; }
        if (!B || B.idx !== cur) { if (B && !B.file) { try { B.bus.disconnect(); } catch {} } enterTrack(cur, nextT, false); }
        else if (B.file) playEl(B.file.el);
        timer = setInterval(schedule, 25);
      }
      apply();
    },
    stop() { if (!playing) return; playing = false; clearInterval(timer); timer = null; if (out) out.gain.setTargetAtTime(0, ctx.currentTime, 0.1); if (B && B.file) setTimeout(() => !playing && B.file.el.pause(), 300); },
    toggle() { want = !want; try { localStorage.setItem('plush-music', want ? '1' : '0'); } catch {} if (want) api.start(); else apply(); return want; },
    duck(on) { ducked = !!on; apply(); },
    sync() { apply(); },                                     // call after the sfx mute toggles
    setTrack(i) {                                            // switches at the next bar (crossfade), persists, starts if music is enabled
      i = Math.round(+i); if (!Number.isFinite(i)) return sel;
      i = ((i % TRACKS.length) + TRACKS.length) % TRACKS.length;
      sel = i; try { localStorage.setItem('plush-track-v2', String(i)); } catch {}
      if (playing && (TRACKS[i].file || TRACKS[cur].file) && i !== cur) { pending = null; enterTrack(i, ctx.currentTime, true); }
      else if (playing) pending = i !== cur ? i : null; else { cur = i; pending = null; }
      if (want) api.start();
      return sel;
    },
    next() { return api.setTrack(sel + 1); },
    prev() { return api.setTrack(sel - 1); },
    // UI cues in the same chip voice (2x louder than the first version; routed past the per-track buses so track switches never touch them)
    move() { if (!cueOK()) return; const t = ctx.currentTime, to = cueBus; note('square', N(76), t, 0.035, 0.05 * CUE, { det: 6, to }); note('triangle', N(64), t, 0.05, 0.06 * CUE, { to }); },
    confirm() { if (!cueOK()) return; const t = ctx.currentTime, to = cueBus; [57, 64, 69].forEach((n, k) => note('square', N(n), t + k * 0.04, 0.18, 0.05 * CUE, { det: 8, to })); bass(N(33), t, 0.35, 1400, 0.2 * CUE, 'sawtooth', to); drum('kick', t, { to, v: CUE }); },
    // Test hook: renders N bars of a track offline and returns { peak, rms } of the final mix (out gain 0.3, as when playing).
    async _render(i, bars) {
      const T = TRACKS[i]; if (T.file) return { name: T.name, file: T.file, peak: null, rms: null };
      const S = 60 / T.bpm / 4, steps = (bars || T.bars) * 16;
      const saved = { ctx, out, mix, cueBus, noiseBuf, crushCurve, waves, B, cur, step };
      try {
        const oc = new OfflineAudioContext(2, Math.ceil(44100 * (steps * S + 1.5)), 44100);
        buildGraph(oc); out.gain.value = level() || 0.3; enterTrack(i, 0, false);
        for (let k = 0; k < steps; k++) T.play(k % (T.bars * 16), k * S, S, k);
        const buf = await oc.startRendering(), d = buf.getChannelData(0); let pk = 0, sq = 0;
        for (let k = 0; k < d.length; k++) { const a = Math.abs(d[k]); if (a > pk) pk = a; sq += d[k] * d[k]; }
        return { name: T.name, peak: pk, rms: Math.sqrt(sq / d.length), seconds: d.length / 44100 };
      } finally { ({ ctx, out, mix, cueBus, noiseBuf, crushCurve, waves, B, cur, step } = saved); }
    },
  };
  return api;
})();
