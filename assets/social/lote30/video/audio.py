"""Soundtrack for batch 30 promo 'YOU'VE SEEN THESE CAT VIDEOS. NOT LIKE THIS.' Code synth, 120 BPM, key lift at 16 s."""
import numpy as np, wave, sys
SR = 44100; B = 0.5
from timeline import STARTS, DUR, DROP, BREAK, BOOM, END_T, TOTAL
N = int(TOTAL * SR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(30)
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(pan, 0)); R[i:i + len(s)] += s * (1 + min(pan, 0))
def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def mx(*a):
    n = max(len(x) for x in a); o = np.zeros(n)
    for x in a: o[:len(x)] += x
    return o
def note(m): return 440 * 2 ** ((m - 69) / 12)
def sq(f, dur, duty=0.5, d=0.15, a=0.002):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.where((t * f) % 1 < duty, 1.0, -1.0) * env(n, a, d)
def tri(f, dur, d=0.3, a=0.003):
    n = int(dur * SR); t = np.arange(n) / SR
    return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * env(n, a, d)
def kick(g=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 120 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g
def noise(dur, d, hp=False):
    n = int(dur * SR); x = rng.standard_normal(n)
    if hp: x = np.diff(np.concatenate([[0], x]))
    return x * env(n, 0.001, d)
def snare(): return mx(noise(0.25, 0.07) * 0.6, tri(190, 0.12, 0.05) * 0.5)
def clap(): return mx(noise(0.2, 0.05, True) * 0.7, noise(0.2, 0.09) * 0.3)
def hat(): return noise(0.05, 0.012, True) * 0.35
def impact():
    n = int(1.4 * SR); t = np.arange(n) / SR; f = 30 + 90 * np.exp(-t * 6)
    return mx(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) * 0.9, noise(1.0, 0.18) * 0.35)
def boom():
    n = int(3.0 * SR); t = np.arange(n) / SR; f = 28 + 140 * np.exp(-t * 4)
    return mx(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.2) * 1.1, noise(2.5, 0.5) * 0.45)
def bell(m, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
            + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * 2.2) * 0.4
def pad(ms, dur, g=0.1, att=0.8):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * note(m) * t + 0.3 * np.sin(2 * np.pi * 5 * t)) + 0.3 * np.sin(4 * np.pi * note(m) * t) for m in ms)
    return s * np.minimum(1, t / att) * np.minimum(1, (dur - t) / 0.6) * g
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = 200 * 2 ** (t / dur * 4)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + noise(dur, 99) * 0.25) * (t / dur) ** 2
def whoosh():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return noise(0.35, 99, True) * np.sin(np.pi * t / 0.35) ** 2 * 0.5

# chords: Am F C G (vi IV I V), lifted +2 from LIFT
PROG = [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62]]
LEAD = [76, 74, 72, 74, 76, 79, 76, 74,  72, 69, 72, 74, 76, 74, 72, 71,
        72, 74, 76, 79, 81, 79, 76, 79,  84, 83, 81, 79, 76, 79, 74, 71]
LIFT = STARTS[4]  # key change for the second half
def tr(t): return 2 if t >= LIFT - 0.01 else 0

# ---- intro (0 -> DROP): soft arpeggio, text hits, riser, silence
for k in range(int(DROP / (B / 2))):
    t = k * B / 2; ch = PROG[(k // 4) % 4]
    add(tri(note(ch[k % len(ch)] + 12), 0.4, 0.25), t, 0.16, 0.2 if k % 2 else -0.2)
add(pad([57, 64, 69], DROP, 0.05, 1.5), 0)
for th in (0.0, 1.0, 2.5):
    add(bell(81, 1.4), th, 0.35); add(kick(0.8), th, 0.7)
add(impact(), 2.5, 0.8)
add(riser(DROP - 2.6), 2.6, 0.6)
g0, g1 = int((DROP - 0.25) * SR), int(DROP * SR)
L[g0:g1] *= np.linspace(1, 0, g1 - g0) ** 3; R[g0:g1] *= np.linspace(1, 0, g1 - g0) ** 3

# ---- main groove (DROP -> BREAK)
nb = int(round((BREAK - DROP) / B))
for b in range(nb):
    t = DROP + b * B; x = tr(t); half2 = t >= STARTS[8] - 0.01
    add(kick(1.0), t, 1.0)
    add(hat(), t + B / 2, 0.9)
    if t >= LIFT - 0.01: add(hat(), t + B / 4, 0.4); add(hat(), t + 3 * B / 4, 0.4)
    if b % 2 == 1: add(snare(), t, 0.8); add(clap(), t, 0.35)
    ch = PROG[(b // 4) % 4]
    for e8 in range(2):  # pumping bass
        add(sq(note(ch[0] - 24 + x + 12 * e8), B / 2 * 0.9, 0.5, 0.1), t + e8 * B / 2, 0.14)
    # chord stabs offbeat
    for m in ch: add(sq(note(m + x), 0.16, 0.25, 0.08), t + B / 2, 0.035)
    # lead
    for e8 in range(2):
        m = LEAD[(b * 2 + e8) % len(LEAD)] + x
        g = 0.075 if t >= LIFT - 0.01 else 0.055
        add(sq(note(m), B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2, g, 0.15)
        add(sq(note(m) * 1.005, B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2 + 0.012, g * 0.7, -0.15)
    if half2:
        for k in range(4): add(hat(), t + k * B / 4, 0.35)
    if b % 8 == 0: add(pad([m + x for m in ch], B * 8, 0.04, 0.3), t)
# hit on every GIF cut
for i, st in enumerate(STARTS):
    add(impact(), st, 0.65 + 0.03 * i); add(bell(84 + tr(st) + (i % 4) * 0, 1.2), st, 0.28, 0.25)
    if i > 0: add(whoosh(), st - 0.3, 0.5)
add(bell(88, 2.0), LIFT, 0.4); add(boom(), LIFT, 0.45)

# ---- breakdown (BREAK -> BOOM): 10 flashes, snare roll, riser, silence
nbk = int(round((BOOM - BREAK) / (B / 4)))
for k in range(nbk):
    add(snare(), BREAK + k * B / 4, 0.25 + 0.55 * k / nbk)
    add(sq(note(69 + 2 + k), B / 4 * 0.9, 0.25, 0.08), BREAK + k * B / 4, 0.05)
add(riser(BOOM - BREAK), BREAK, 0.8)
g0, g1 = int((BOOM - 0.3) * SR), int(BOOM * SR)
L[g0:g1] *= np.linspace(1, 0, g1 - g0) ** 3; R[g0:g1] *= np.linspace(1, 0, g1 - g0) ** 3

# ---- BOOM: full drop on the grid (BOOM -> END_T)
add(boom(), BOOM, 1.0)
nb = int(round((END_T - BOOM) / B))
for b in range(nb):
    t = BOOM + b * B; x = 2
    add(kick(1.0), t, 1.0); add(hat(), t + B / 2, 0.9); add(hat(), t + B / 4, 0.4); add(hat(), t + 3 * B / 4, 0.4)
    if b % 2 == 1: add(snare(), t, 0.85); add(clap(), t, 0.4)
    ch = PROG[(b // 2) % 4]
    for e8 in range(2): add(sq(note(ch[0] - 24 + x + 12 * e8), B / 2 * 0.9, 0.5, 0.1), t + e8 * B / 2, 0.15)
    for e8 in range(2):
        m = LEAD[16 + (b * 2 + e8) % 16] + x
        add(sq(note(m), B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2, 0.085, 0.15)
        add(sq(note(m) * 1.005, B / 2 * 0.95, 0.25, 0.22), t + e8 * B / 2 + 0.012, 0.06, -0.15)
    if b % 4 == 0: add(bell(86, 1.5), t, 0.3)
# ---- end card: pad + bells, breathing room
add(pad([59, 62, 66, 71], TOTAL - END_T + 0.3, 0.07, 0.3), END_T - 0.3)
add(impact(), END_T, 0.6)
for k, m in enumerate([86, 83, 81, 78, 83]):
    add(bell(m, 2.2), END_T + 0.5 + k * 0.5, 0.33)

mix = np.stack([L, R], 1); mix = np.tanh(mix * 1.1) * 0.9
fade = int(1.8 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = mix / np.abs(mix).max() * 0.92
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
