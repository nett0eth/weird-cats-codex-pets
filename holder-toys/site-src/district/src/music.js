// Sound: a soft chiptune loop (tools/make-music.mjs) plus tiny synthesized
// effects — quiet paw steps while you walk and a meow when you greet a cat.
// Browsers block audio until the visitor interacts, so everything starts on the
// first tap, click or key press unless the visitor turned sound off before.
// One HUD button controls it all; the choice is remembered and the loop pauses
// while the tab is hidden.

const KEY = 'weird-cats-district:music';
const MUSIC_VOLUME = 0.4;

let wanted = true;
let unlocked = false;
let ac = null;       // AudioContext for the effects, created on first interaction
let noise = null;    // shared white-noise buffer for paw steps

function context() {
  if (!ac) {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    ac = new Ctx();
    noise = ac.createBuffer(1, Math.floor(ac.sampleRate * 0.06), ac.sampleRate);
    const data = noise.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  }
  if (ac.state === 'suspended') ac.resume();
  return ac;
}

const canPlay = () => wanted && unlocked && !document.hidden;

export const sfx = {
  // A short 8-bit victory arpeggio (C E G C', then a held chord).
  win() {
    if (!canPlay()) return;
    const c = context();
    if (!c) return;
    const t = c.currentTime;
    const notes = [[523.25, 0], [659.25, 0.1], [783.99, 0.2], [1046.5, 0.3]];
    const chord = [523.25, 659.25, 783.99, 1046.5];
    const play = (freq, at, dur, level, type = 'square') => {
      const osc = c.createOscillator();
      osc.type = type;
      osc.frequency.value = freq;
      const gain = c.createGain();
      gain.gain.setValueAtTime(0.0001, t + at);
      gain.gain.exponentialRampToValueAtTime(level, t + at + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, t + at + dur);
      const soft = c.createBiquadFilter();
      soft.type = 'lowpass';
      soft.frequency.value = 2600;
      osc.connect(soft).connect(gain).connect(c.destination);
      osc.start(t + at);
      osc.stop(t + at + dur + 0.02);
    };
    for (const [freq, at] of notes) play(freq, at, 0.14, 0.07);
    for (const freq of chord) play(freq, 0.42, 1.1, 0.035, 'triangle');
  },

  // A soft paw tap: a few ms of band-passed noise, slightly different each time.
  step() {
    if (!canPlay()) return;
    const c = context();
    if (!c) return;
    const t = c.currentTime;
    const src = c.createBufferSource();
    src.buffer = noise;
    const band = c.createBiquadFilter();
    band.type = 'bandpass';
    band.frequency.value = 900 + Math.random() * 500;
    band.Q.value = 1.2;
    const gain = c.createGain();
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(0.045 + Math.random() * 0.015, t + 0.004);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
    src.connect(band).connect(gain).connect(c.destination);
    src.start(t);
    src.stop(t + 0.06);
  },

  // "Mi-aow": a buzzy voice whose pitch rises then falls, through a formant
  // that opens (ee → ah) and closes (ow). `seed` gives each cat its own pitch.
  meow(seed = 0) {
    if (!canPlay()) return;
    const c = context();
    if (!c) return;
    const t = c.currentTime;
    const f0 = 480 + ((seed * 37) % 11) * 26 + Math.random() * 20;
    const dur = 0.5 + ((seed * 13) % 5) * 0.03;

    const voice = c.createOscillator();
    voice.type = 'sawtooth';
    voice.frequency.setValueAtTime(f0 * 0.85, t);
    voice.frequency.exponentialRampToValueAtTime(f0 * 1.3, t + dur * 0.28);
    voice.frequency.exponentialRampToValueAtTime(f0 * 0.72, t + dur);

    const vibrato = c.createOscillator();
    const vibratoDepth = c.createGain();
    vibrato.frequency.value = 7;
    vibratoDepth.gain.value = f0 * 0.015;
    vibrato.connect(vibratoDepth).connect(voice.frequency);

    const formant = c.createBiquadFilter();
    formant.type = 'bandpass';
    formant.Q.value = 3.5;
    formant.frequency.setValueAtTime(1200, t);
    formant.frequency.linearRampToValueAtTime(2300, t + dur * 0.3);
    formant.frequency.linearRampToValueAtTime(900, t + dur);

    const soft = c.createBiquadFilter();
    soft.type = 'lowpass';
    soft.frequency.value = 3200;

    const gain = c.createGain();
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(0.16, t + 0.05);
    gain.gain.setValueAtTime(0.16, t + dur * 0.55);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);

    voice.connect(formant).connect(soft).connect(gain).connect(c.destination);
    voice.start(t);
    vibrato.start(t);
    voice.stop(t + dur + 0.02);
    vibrato.stop(t + dur + 0.02);
  },
};

export function setupMusic(button) {
  const audio = new Audio('assets/district-loop.mp3');
  audio.loop = true;
  audio.preload = 'none';
  audio.volume = MUSIC_VOLUME;

  try { wanted = localStorage.getItem(KEY) !== 'off'; } catch { wanted = true; }

  const render = () => {
    button.setAttribute('aria-pressed', String(wanted));
    button.setAttribute('aria-label', wanted ? 'Turn sound off' : 'Turn sound on');
    button.classList.toggle('is-on', wanted && !audio.paused);
  };
  const play = () => { if (wanted && !document.hidden) audio.play().then(render, render); };

  button.addEventListener('click', (event) => {
    event.stopPropagation();
    unlocked = true;
    wanted = !wanted;
    try { localStorage.setItem(KEY, wanted ? 'on' : 'off'); } catch { /* private mode */ }
    if (wanted) { context(); play(); } else audio.pause();
    render();
  });

  const unlock = () => {
    if (unlocked) return;
    unlocked = true;
    if (wanted) context();
    play();
  };
  window.addEventListener('pointerdown', unlock, { once: true, capture: true });
  window.addEventListener('keydown', unlock, { once: true, capture: true });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) audio.pause();
    else if (unlocked) play();
  });
  audio.addEventListener('pause', render);
  audio.addEventListener('play', render);
  render();
}
