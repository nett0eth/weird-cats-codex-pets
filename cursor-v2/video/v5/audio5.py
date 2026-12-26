import json, numpy as np, wave
SR = 44100
m = json.load(open('/home/user/vid5/meta.json')); T = m['total']; B = m['B']; N = int(T * SR) + SR
mus = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(11)
def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    j = min(N, i + len(sig)); buf[i:j] += sig[:j - i] * g
def tt(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.004, d=None):
    t = np.arange(n) / SR; e = np.minimum(1, t / a)
    if d: e = e * np.exp(-t / d)
    return e
def sq(f, d, duty=0.5): t = tt(d); return np.where((t * f) % 1 < duty, 1.0, -1.0)
def tri(f, d): t = tt(d); return 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
def saw(f, d): t = tt(d); return 2 * ((t * f) % 1) - 1
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
note = lambda s: 440 * 2 ** ((s - 69) / 12)
def kick(g=1.0): t = tt(0.26); f = 160 * np.exp(-t * 28) + 46; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13) * g
def snare(): t = tt(0.2); return (noise(0.2) * 0.75 + np.sin(2 * np.pi * 185 * t) * 0.4) * np.exp(-t * 20)
def hat(o=False): d = 0.16 if o else 0.05; t = tt(d); x = noise(d); x = x - lp(x, 6); return x * np.exp(-t * (22 if o else 85)) * 0.6
def pluck(n, d, duty=0.25, dec=0.12): return sq(note(n), d, duty) * env(int(d * SR), 0.003, dec)
def bass(n, d): x = sq(note(n), d, 0.5) * 0.6 + tri(note(n), d) * 0.8; return lp(x, 9) * env(len(x), 0.003, 0.22)
def lead(n, d): t = tt(d); f = note(n) * (1 + 0.006 * np.sin(2 * np.pi * 6 * t)); x = np.where((np.cumsum(f) / SR) % 1 < 0.33, 1.0, -1.0); return x * env(len(x), 0.008, 0.35)
PROG = [(45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62]), (40, [56, 59, 64])]  # Am F G E
MEL = [[69, None, 72, 69, 76, None, 74, 72], [72, None, 69, None, 65, 69, 72, None], [71, None, 74, 71, 79, None, 74, 71], [68, 71, 76, None, 80, 76, 71, 68]]
def bar(b0, nb, idx, lvl, tr=0, off=0):
    root, ch = PROG[idx % 4]; root += tr; ch = [c + tr for c in ch]
    for i in range(nb):
        t = (b0 + i) * B; bi = i + off
        add(mus, t, kick(), 0.95)
        add(mus, t, bass(root - 12, B * 0.48), 0.30); add(mus, t + B / 2, bass(root if bi % 2 else root - 12 + 7, B * 0.42), 0.26)
        add(mus, t + B / 2, hat(lvl >= 2 and bi % 4 == 3), 0.22)
        if lvl >= 1:
            add(mus, t, hat(), 0.12)
            if bi % 2 == 1: add(mus, t, snare(), 0.38)
            for k in range(4): add(mus, t + k * B / 4, pluck(ch[(bi * 4 + k) % 3] + 12, B / 4 * 0.85, 0.125, 0.05), 0.075)
        if lvl >= 2:
            for k in range(2):
                n = MEL[idx % 4][(bi * 2 + k) % 8]
                if n: add(mus, t + k * B / 2, lead(n + tr, B * 0.5), 0.15)
        if lvl >= 3:
            for k in (1, 3): add(mus, t + k * B / 4, hat(), 0.14)
            add(mus, t, pluck(ch[0] + 24, B * 0.3, 0.5, 0.08), 0.05); add(mus, t + B * 0.75, kick(0.6), 0.5)
# intro: low pulse + riser into the drop
for i in range(5): add(mus, i * B, bass(33, B * 0.5), 0.22 + 0.05 * i)
n = int(5 * B * SR); r = noise(5 * B); r = r - lp(r, 30); add(mus, 0, r * np.linspace(0, 1, n) ** 3, 0.16)
t = tt(5 * B); add(mus, 0, np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / t[-1]) ** 2) / SR) * (t / t[-1]) ** 2, 0.07)
bar(5, 3, 0, 0, off=1)                                   # the drop
idx = 1
for b0 in range(8, 64, 4):
    lvl = 0 if b0 < 20 else 1 if b0 < 32 else 2 if b0 < 44 else 3
    tr = 0 if b0 < 44 else 2 if b0 < 56 else 3
    if b0 >= 56:  # deadline: strip back, tension arps climbing
        root, ch = PROG[idx % 4]
        for i in range(4):
            tb = (b0 + i) * B; step = (b0 - 56 + i)
            add(mus, tb, kick(), 0.9); add(mus, tb + B / 2, kick(0.7), 0.5 if step >= 4 else 0)
            for k in range(4): add(mus, tb + k * B / 4, pluck(57 + 3 + step + (12 if k % 2 else 0), B / 4 * 0.8, 0.125, 0.05), 0.09 + 0.008 * step)
            add(mus, tb, bass(33 + 3, B * 0.9), 0.3)
            if step >= 6:
                for k in range(4): add(mus, tb + k * B / 4, snare(), 0.2 + 0.05 * k + 0.1 * (step - 6))
    else: bar(b0, 4, idx, lvl, tr)
    idx += 1
n = int(8 * B * SR); r = noise(8 * B); r = r - lp(r, 20); add(mus, 56 * B, r * np.linspace(0, 1, n) ** 2.5, 0.14)
# record-scratch stop at beat 64
t = tt(0.45); add(mus, 64 * B, saw(1, 0.45) * 0 + np.sin(2 * np.pi * np.cumsum(330 * np.exp(-t * 7) + 30) / SR) * np.exp(-t * 5), 0.5)
# return: full band, up a third, through the outro
bar(71, 4, 0, 3, 3); bar(75, 4, 1, 3, 3); bar(79, 4, 2, 3, 3)
for nn, g in ((45 + 3 - 12, 0.5), (57 + 3, 0.22), (60 + 3, 0.2), (64 + 3, 0.2), (72 + 3, 0.16)):
    d = 4 * B; add(mus, 83 * B, (sq(note(nn), d, 0.3) * 0.5 + tri(note(nn), d)) * env(int(d * SR), 0.004, 0.7), g)
add(mus, 83 * B, kick(), 1.0); add(mus, 83 * B, snare(), 0.5); add(mus, 83 * B, hat(True), 0.4)
# ---------------- v5: splice a 20-beat groove for the desktop demo in at beat 5
_old = mus; mus = np.zeros(N)
bar(0, 4, 0, 1); bar(4, 4, 1, 1); bar(8, 4, 2, 2); bar(12, 4, 3, 2); bar(16, 4, 0, 2)
_i5 = int(round(5 * B * SR)); _L = int(round(20 * B * SR))
mus = np.concatenate([_old[:_i5], mus[:_L], _old[_i5:]])[:N]
# ---------------- sfx
def meow(p=1.0, sad=False):
    d = 0.6 if not sad else 0.8; t = tt(d); k = t / d
    f = np.interp(k, [0, 0.22, 0.8, 1], [430, 820, 480, 440] if not sad else [700, 640, 420, 330]) * p * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
    ph = np.cumsum(f) / SR; s = np.sin(2 * np.pi * ph) * 0.6 + np.sin(4 * np.pi * ph) * 0.35 + np.sin(6 * np.pi * ph) * 0.2 + (2 * (ph % 1) - 1) * 0.1
    return s * np.interp(k, [0, 0.07, 0.55, 0.95, 1], [0, 1, 0.85, 0, 0])
def slap(big=False): t = tt(0.14); return (noise(0.14) * np.exp(-t * 42) + np.sin(2 * np.pi * (190 if big else 300) * t) * np.exp(-t * 28)) * (1.35 if big else 1)
def thump(): t = tt(0.35); f = 90 * np.exp(-t * 8) + 35; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + noise(0.35) * np.exp(-t * 40) * 0.3
def whoosh(d=0.22): t = tt(d); x = noise(d); x = lp(x, 14) - lp(x, 60); return x * np.sin(np.pi * t / d) ** 2 * 3
def ding():
    t = tt(0.5); return (sq(880, 0.5, 0.5) * (t < 0.12) + sq(659, 0.5, 0.5) * (t >= 0.12)) * np.exp(-t * 6) * 0.5
def zap():
    d = 0.5; t = tt(d); f = np.where((t * 28).astype(int) % 2 == 0, 1500, 320) * (1 - 0.5 * t / d); x = np.where((np.cumsum(f) / SR) % 1 < 0.5, 1.0, -1.0)
    g = (rng.uniform(0, 1, 40)[(t * 80).astype(int)] > 0.3); return (x * 0.5 + noise(d) * 0.35) * g * np.exp(-t * 3.5)
def glass(d=0.7, n=14):
    out = np.zeros(int(d * SR))
    for _ in range(n):
        f = rng.uniform(1800, 6500); t0 = rng.uniform(0, 0.18); t = tt(d - t0); s = np.sin(2 * np.pi * f * t) * np.exp(-t * rng.uniform(9, 22)); out[int(t0 * SR):int(t0 * SR) + len(s)] += s * 0.25
    x = noise(d); x = x - lp(x, 8); return out + x * np.exp(-tt(d) * 16) * 0.8
def crash(): t = tt(0.9); f = 900 * np.exp(-t * 3.2) + 90; return (2 * ((np.cumsum(f) / SR) % 1) - 1) * np.exp(-t * 2.2) * 0.4 * (1 + 0.5 * np.sin(2 * np.pi * 11 * t))
def snore():
    d = 0.7; t = tt(d); x = lp(noise(d), 40) * 6 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * t))); return x * np.sin(np.pi * t / d) ** 1.5 + np.sin(2 * np.pi * 75 * t) * 0.25 * np.sin(np.pi * t / d)
def purr(): d = 1.1; t = tt(d); return lp(noise(d), 30) * 5 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 26 * t))) * np.sin(np.pi * t / d)
def tick(f=1900): t = tt(0.035); return sq(f, 0.035) * np.exp(-t * 130) * 0.5
def boom(): t = tt(0.9); f = 120 * np.exp(-t * 9) + 38; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 1.3 + noise(0.9) * np.exp(-t * 9) * 0.5
def rollfx(): d = 0.9; t = tt(d); f = 300 + 250 * np.sin(2 * np.pi * 2.2 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.35
def blip(a, b, d=0.18): t = tt(d); f = np.linspace(a, b, len(t)); return np.where((np.cumsum(f) / SR) % 1 < 0.5, 1.0, -1.0) * np.exp(-t * 8) * 0.4
for e in m['ev']:
    t, k = e['t'], e['k']
    if k == 'tick': add(fx, t, tick(), 0.5); add(fx, t + B / 2, tick(1400), 0.25)
    elif k == 'tock': add(fx, t, tick(1100), 0.7); add(fx, t + B / 2, tick(1700), 0.45)
    elif k == 'tickhi': add(fx, t, blip(900, 1400, 0.12), 0.6)
    elif k == 'ding': add(fx, t, ding(), 0.6); add(fx, t, thump(), 0.5)
    elif k in ('drop', 'drop2'): add(fx, t, boom(), 0.9); add(fx, t, glass(0.5, 6), 0.25)
    elif k == 'poof': add(fx, t, whoosh(0.3), 0.6); add(fx, t, blip(300, 1500, 0.25), 0.5)
    elif k == 'meow': add(fx, t, meow(1.05), 0.5)
    elif k == 'meow_sad': add(fx, t, meow(0.9, True), 0.45)
    elif k == 'slap': add(fx, t, slap(), 0.7)
    elif k == 'slam': add(fx, t, slap(True), 0.8); add(fx, t, thump(), 0.6)
    elif k == 'whoosh': add(fx, t, whoosh(), 0.45)
    elif k == 'cut': add(fx, t, thump(), 0.7); add(fx, t, snare(), 0.5); add(fx, t - 0.16, whoosh(0.18), 0.4)
    elif k == 'mug': add(fx, t, glass(), 0.7); add(fx, t + 0.25, blip(700, 250, 0.3), 0.4)
    elif k == 'roll': add(fx, t, rollfx(), 0.5)
    elif k == 'zap': add(fx, t, zap(), 0.5)
    elif k == 'purr': add(fx, t, purr(), 0.5)
    elif k == 'crash': add(fx, t, crash(), 0.6)
    elif k == 'thud': add(fx, t, thump(), 0.9); add(fx, t, slap(True), 0.5)
    elif k == 'hat': add(fx, t, blip(900, 300, 0.3), 0.5)
    elif k == 'stop': pass
    elif k == 'snore': add(fx, t, snore(), 0.3)
    elif k == 'smash': add(fx, t, glass(0.9, 22), 0.8); add(fx, t, slap(True), 0.9)
    elif k == 'thump': add(fx, t, thump(), 0.9)
for c in m['cap']: add(fx, c['t'], thump(), 0.5)
fade = np.ones(N); a = int((T - 0.5) * SR); b = int(T * SR); fade[a:b] = np.linspace(1, 0, b - a); fade[b:] = 0
out = np.tanh((mus * 0.6 + fx * 0.85) * 1.1) * fade
out = out[:int(T * SR)]; out = out / np.max(np.abs(out)) * 0.9
st = np.stack([out, out], 1)
with wave.open('/home/user/vid5/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print('audio ok', T)
