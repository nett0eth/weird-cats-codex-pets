"""Soundtrack for 'THE LONGEST 10 SECONDS' (batch 29 New Year video). Pure code synth, 120 BPM."""
import numpy as np, wave, sys
SR = 44100
B = 0.5  # beat seconds
SEG = [7, 7, 6, 6, 6, 5, 5, 5, 4, 4]
INTRO = 5
T0 = INTRO * B
STARTS = list(np.cumsum([0] + SEG[:-1]) * B + T0)
ZERO = T0 + sum(SEG) * B  # 30.0
TOTAL = 41.0
N = int(TOTAL * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(pan, 0)); R[i:i + len(s)] += s * (1 + min(pan, 0))

def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def mx(*a):
    n=max(len(x) for x in a); o=np.zeros(n)
    for x in a: o[:len(x)]+=x
    return o

def note(m): return 440 * 2 ** ((m - 69) / 12)

def sq(f, dur, duty=0.5, d=0.15, a=0.002):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.where((t * f) % 1 < duty, 1.0, -1.0) * env(n, a, d)

def tri(f, dur, d=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * env(n, 0.003, d)

def kick(g=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g

def noise(dur, d, hp=False):
    n = int(dur * SR); x = rng.standard_normal(n)
    if hp: x = np.diff(np.concatenate([[0], x]))
    return x * env(n, 0.001, d)

def snare(): return mx(noise(0.25, 0.07) * 0.6, tri(190, 0.12, 0.05) * 0.5)

def hat(): return noise(0.05, 0.012, True) * 0.35

def tick(hi=True):
    n = int(0.04 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (2400 if hi else 1700) * t) * np.exp(-t * 160)

def impact():
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = 30 + 90 * np.exp(-t * 6)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5)
    return mx(sub * 0.9, noise(1.0, 0.18) * 0.35)

def bell(m, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
            + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * 2.2) * 0.4

def boom():
    n = int(3.0 * SR); t = np.arange(n) / SR
    f = 28 + 140 * np.exp(-t * 4)
    _b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.2) * 1.1
    return mx(_b, noise(2.5, 0.5) * 0.45)

def crackle(dur):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * 60)):
        i = rng.integers(0, n - 800); x[i:i + 800] += rng.standard_normal(800) * np.exp(-np.arange(800) / 90)
    return x * 0.25

def pad(ms, dur, g=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * note(m) * t + 0.3 * np.sin(2 * np.pi * 5 * t)) for m in ms)
    e = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 1.2)
    return s * e * g

def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 200 * 2 ** (t / dur * 4)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + noise(dur, 99) * 0.25
    return s * (t / dur) ** 2

# ---- intro: ticking clock + low pad
for k in range(int(ZERO / B)):
    t = k * B
    add(tick(True), t, 0.35, -0.3); add(tick(False), t + B / 2, 0.22, 0.3)
add(pad([45, 52, 57], ZERO + 0.2, 0.06), 0)

for t_hit in (0.0, 1.0, 1.5):
    add(impact(), t_hit, 0.7); add(kick(1.0), t_hit, 1.0); add(bell(69, 1.2), t_hit, 0.35)
for k in range(4):
    add(sq(note(45 - 12), 0.22, 0.5, 0.12), k * B, 0.1)
# ---- countdown
prog = [[45, 52], [41, 48], [48, 55], [43, 50]]  # Am F C G roots
for si, st in enumerate(STARTS):
    nb = SEG[si]
    add(impact(), st, 0.8 + si * 0.02)
    add(bell(72 + si, 1.6), st, 0.55 + si * 0.02, 0.2)
    add(bell(79 + si, 1.6), st + 0.02, 0.3, -0.2)
    for b in range(nb):
        t = st + b * B
        if b > 0 or si == 0: add(kick(0.9), t, 0.9)
        if si >= 3:
            add(hat(), t + B / 2, 0.8)
        if si >= 5:
            add(hat(), t + B / 4, 0.5); add(hat(), t + 3 * B / 4, 0.5)
        if si >= 2 and b % 2 == 1: add(snare(), t, 0.7)
        root = prog[(si + b // 2) % 4][0]
        for e8 in range(2):
            add(sq(note(root - 12 + (12 if e8 else 0)), B / 2 * 0.9, 0.5, 0.12), t + e8 * B / 2, 0.11)
    if si >= 8:  # snare roll
        for k in range(nb * 4):
            add(snare(), st + k * B / 4, 0.25 + 0.5 * k / (nb * 4))
add(riser(ZERO - STARTS[6] - 0.25), STARTS[6], 0.7)
# silence gap just before zero
gap0, gap1 = int((ZERO - 0.22) * SR), int(ZERO * SR)
L[gap0:gap1] *= np.linspace(1, 0, gap1 - gap0) ** 3; R[gap0:gap1] *= np.linspace(1, 0, gap1 - gap0) ** 3

# ---- ZERO: boom + drop (30 -> 37)
add(boom(), ZERO, 1.0)
add(crackle(6.5), ZERO + 0.3, 1.0, -0.4); add(crackle(6.5), ZERO + 0.5, 1.0, 0.4)
lead = [76, 79, 81, 79, 76, 74, 72, 74, 76, 79, 84, 83, 81, 79, 76, 79]
DROP_END = ZERO + 7.0
nb = int((DROP_END - ZERO) / B)
for b in range(nb):
    t = ZERO + b * B
    add(kick(1.0), t, 1.0)
    add(hat(), t + B / 2, 0.9); add(hat(), t + B / 4, 0.4); add(hat(), t + 3 * B / 4, 0.4)
    if b % 2 == 1: add(snare(), t, 0.85)
    root = prog[(b // 2) % 4][0]
    for e8 in range(2):
        add(sq(note(root - 12 + 12 * e8), B / 2 * 0.9, 0.5, 0.12), t + e8 * B / 2, 0.13)
    for e8 in range(2):
        m = lead[(b * 2 + e8) % len(lead)]
        add(sq(note(m), B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2, 0.075, 0.15)
        add(sq(note(m) * 1.005, B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2 + 0.012, 0.05, -0.15)
    if b % 4 == 0: add(bell(84, 1.5), t, 0.3)

# ---- outro: pad + bells, fade
add(pad([57, 60, 64, 69], TOTAL - DROP_END + 0.3, 0.07), DROP_END - 0.3)
add(impact(), DROP_END, 0.6)
for k, m in enumerate([84, 81, 79, 76]):
    add(bell(m, 2.0), DROP_END + 0.5 + k * 0.5, 0.35)

mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.1) * 0.9
fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
pk = np.abs(mix).max(); mix = mix / pk * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', ZERO, [round(s, 2) for s in STARTS])
