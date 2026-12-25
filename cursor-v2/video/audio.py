import json, numpy as np, wave
SR = 44100
tl = json.load(open('/tmp/vid/tl.json')); m = json.load(open('/tmp/vid/meta.json'))
T = tl['total']; INTRO = tl['intro']; N = int(T * SR) + SR
mus = np.zeros(N); fx = np.zeros(N)
rng = np.random.default_rng(7)
def add(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig)); buf[i:j] += sig[:j - i] * g
def env(n, a=0.005, d=None):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) if a > 0 else np.ones(n)
    if d: e *= np.exp(-t / d)
    return e
def sq(f, dur, duty=0.5):
    t = np.arange(int(dur * SR)) / SR; return np.where((t * f) % 1 < duty, 1.0, -1.0)
def tri(f, dur):
    t = np.arange(int(dur * SR)) / SR; return 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
def kick():
    n = int(0.25 * SR); t = np.arange(n) / SR; f = 150 * np.exp(-t * 30) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
def snare():
    n = int(0.18 * SR); t = np.arange(n) / SR
    return (rng.uniform(-1, 1, n) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 22)
def hat():
    n = int(0.05 * SR); return rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR * 90) * 0.5
BPM = 140; B = 60 / BPM
note = lambda s: 440 * 2 ** ((s - 69) / 12)
prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
# intro riser + pulse
t = 0.0
while t < INTRO - 0.01:
    add(mus, t, sq(note(45), B * 0.45, 0.25) * env(int(B * 0.45 * SR), 0.003, 0.12), 0.12 * (0.4 + t / INTRO))
    t += B / 2
n = int(INTRO * SR); rs = rng.uniform(-1, 1, n) * np.linspace(0, 1, n) ** 2
add(mus, 0, rs, 0.10)
# main loop from INTRO to end-0.6
bar = 0; t = INTRO; END = T - 0.9
while t < END:
    root, ch = prog[bar % 4]
    for b in range(4):
        tb = t + b * B
        if tb >= END: break
        add(mus, tb, kick(), 0.9)
        if b in (1, 3): add(mus, tb, snare(), 0.35)
        for h in range(2): add(mus, tb + h * B / 2, hat(), 0.18)
        for h in range(2):
            add(mus, tb + h * B / 2, sq(note(root - 12 + (12 if h else 0)), B * 0.45, 0.5) * env(int(B * 0.45 * SR), 0.002, 0.15), 0.16)
        for k in range(4):
            nn = ch[(b * 4 + k) % 3] + 12
            add(mus, tb + k * B / 4, sq(note(nn), B / 4 * 0.8, 0.125) * env(int(B / 4 * 0.8 * SR), 0.002, 0.05), 0.07)
    if bar % 2 == 1:
        mel = [69, 72, 76, 74] if bar % 4 == 1 else [72, 71, 67, 69]
        for k, nn in enumerate(mel): add(mus, t + k * B, tri(note(nn), B * 0.9) * env(int(B * 0.9 * SR), 0.01, 0.3), 0.14)
    t += 4 * B; bar += 1
# sfx
def meow(pitch=1.0, loud=1.0):
    d = 0.6; n = int(d * SR); tt = np.arange(n) / SR
    f = np.interp(tt, [0, 0.14, 0.5, 0.6], [420, 800, 470, 450]) * pitch * (1 + 0.02 * np.sin(2 * np.pi * 7 * tt))
    ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1
    # crude formant: mix harmonics weighted
    s = np.sin(2 * np.pi * ph) * 0.6 + np.sin(4 * np.pi * ph) * 0.35 + np.sin(6 * np.pi * ph) * 0.2 + s * 0.1
    e = np.interp(tt, [0, 0.04, 0.32, 0.56, 0.6], [0, 1, 0.85, 0, 0])
    return s * e * loud
def slap(big=False):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return (rng.uniform(-1, 1, n) * np.exp(-tt * 45) + np.sin(2 * np.pi * (300 if not big else 200) * tt) * np.exp(-tt * 30)) * (1.3 if big else 1)
def poof():
    n = int(0.25 * SR); tt = np.arange(n) / SR; s = rng.uniform(-1, 1, n)
    s = np.convolve(s, np.ones(12) / 12, 'same'); return s * np.exp(-tt * 14) * 1.5 + np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 30) * 0.3
def tick():
    n = int(0.03 * SR); return sq(1800, 0.03) * np.exp(-np.arange(n) / SR * 150) * 0.4
def crash():
    d = 0.9; n = int(d * SR); tt = np.arange(n) / SR; f = 500 * np.exp(-tt * 3) + 60
    return (2 * ((np.cumsum(f) / SR) % 1) - 1) * np.exp(-tt * 2.5) * 0.4
def thump():
    n = int(0.35 * SR); tt = np.arange(n) / SR; f = 90 * np.exp(-tt * 8) + 35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) + rng.uniform(-1, 1, n) * np.exp(-tt * 40) * 0.3
for e in m['ev']:
    t = INTRO + e['t']; k = e['k']
    if k == 'slap': add(fx, t + 0.33, slap(), 0.5)
    elif k == 'slam': add(fx, t + 0.33, slap(True), 0.6)
    elif k.startswith('meow'): i = int(k[-1]); add(fx, t + 0.12, meow(0.95 + 0.05 * i, [0.5, 0.75, 1.0][i]), 0.6)
    elif k == 'crash': add(fx, t - 0.1, crash(), 0.6); add(fx, t + 1.0, meow(1.35, 0.9), 0.5); add(fx, t + 1.0, slap(True), 0.5)
    elif k == 'poof': add(fx, t, poof(), 0.35)
    elif k == 'tick': add(fx, t, tick(), 0.6)
for c in m['cap']: add(fx, INTRO + c['t'], thump(), 0.55)
for tt in (0.15, 1.25): add(fx, tt, thump(), 0.7)
o0 = INTRO + tl['nrec']
for tt in (0.9, 1.6): add(fx, o0 + tt, thump(), 0.6)
add(fx, o0 + 0.4, meow(1.1, 1.0), 0.5)
# ending: fade music over last 0.9s
fade = np.ones(N); a = int((T - 1.6) * SR); b = int(T * SR); fade[a:b] = np.linspace(1, 0, b - a); fade[b:] = 0
out = (mus * 0.55 * fade + fx * 0.8)[:int(T * SR)]
out = out / max(1e-9, np.max(np.abs(out))) * 0.89
st = np.stack([out, out], 1)
with wave.open('/tmp/vid/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', T)
