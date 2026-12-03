# sfx.py : code sound design (48 kHz stereo float) -> ../audio/sfx.wav
import numpy as np, wave
SR = 48000; DUR = 36.5
out = np.zeros((int(SR * DUR), 2), np.float32)
rng = np.random.default_rng(1)
def add(t, x, g=1.0, pan=0.0):
    i = int(t * SR); x = x[: len(out) - i] * g
    out[i:i + len(x), 0] += x * (1 - max(0, pan)); out[i:i + len(x), 1] += x * (1 + min(0, pan))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def knock():
    n = int(.5 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (95 * t + 40 * (1 - np.exp(-t / .01)) * .01)) * env(n, .001, .09)
    wood = np.sin(2 * np.pi * 420 * t) * env(n, .0005, .025) * .5
    click = rng.standard_normal(n) * env(n, .0002, .006) * .6
    x = body + wood + click
    # small room echo
    e = np.zeros_like(x); d = int(.085 * SR); e[d:] = x[:-d] * .25; return (x + e) * .9
def boom(dec=1.2, f0=55):
    n = int(dec * 3 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.5 * np.exp(-t / .05)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * env(n, .002, dec) + rng.standard_normal(n) * env(n, .001, .05) * .3)
def thud():
    n = int(.4 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 70 * t) * env(n, .001, .07) + rng.standard_normal(n) * env(n, .0005, .02) * .5
def whoosh(L=.35):
    n = int(L * SR); x = rng.standard_normal(n); a = np.sin(np.linspace(0, np.pi, n)) ** 2
    y = np.zeros(n); c = 0.0
    for i in range(n): k = .02 + .3 * a[i]; c += k * (x[i] - c); y[i] = c
    return y * a * .8
def riser(L):
    n = int(L * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    y = np.zeros(n); c = 0.0
    for i in range(0, n): k = .01 + .4 * (t[i] / L) ** 2; c += k * (x[i] - c); y[i] = c
    tone = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / L) ** 2) / SR) * .15
    return (y + tone) * (t / L) ** 2
def rumble(L):
    n = int(L * SR); x = rng.standard_normal(n); y = np.zeros(n); c = 0.0
    for i in range(n): c += .004 * (x[i] - c); y[i] = c
    y /= np.abs(y).max() + 1e-6; return y * np.sin(np.linspace(0, np.pi, n)) ** .5
for k in (0.58, 1.5, 2.96): add(k, knock(), 1.0)
add(20.25, knock(), 1.1)
add(3.2, riser(.8), .5); add(4.0, boom(1.0), .9)
for g in (8.0, 10.0, 12.0, 14.0): add(g, whoosh(.3), .5, -.3); add(g + .5, thud(), .9)
add(16.0, whoosh(.3), .45, .3); add(18.0, boom(.6, 70), .6); add(19.0, thud(), .7)
add(20.6, rumble(2.6), .45); add(22.0, boom(1.4, 45), .9); add(26.6, riser(1.4), .35); add(28.0, boom(1.6, 40), 1.0)
for h in (4.0, 6.0, 16.0, 22.6): add(h, thud(), .35)
w = wave.open('../audio/sfx.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out * .7, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print('ok', np.abs(out).max())
