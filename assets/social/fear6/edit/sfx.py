# sfx.py : code sound design (48 kHz stereo float) -> ../audio/sfx.wav
import numpy as np, wave
SR = 48000; DUR = 37.5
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

def heart():
    n=int(.6*SR); t=np.arange(n)/SR
    a=np.sin(2*np.pi*48*t)*env(n,.002,.08); b=np.zeros(n); d=int(.18*SR); b[d:]=a[:-d]*.7
    return a+b
def crack():
    n=int(.35*SR); x=rng.standard_normal(n)*env(n,.0003,.03); t=np.arange(n)/SR
    return x+np.sin(2*np.pi*2400*t)*env(n,.0003,.01)*.4
def click():
    n=int(.25*SR); t=np.arange(n)/SR
    return rng.standard_normal(n)*env(n,.0002,.004)+np.sin(2*np.pi*160*t)*env(n,.001,.04)*.8
def alarm(L):
    n=int(L*SR); t=np.arange(n)/SR; return np.sign(np.sin(2*np.pi*880*t))*(np.sin(2*np.pi*4*t)>0)*.12
for k in (0.05, 0.75, 1.35): add(k, heart(), 1.0)
add(1.0, crack(), .9, -.2); add(1.5, crack(), 1.0, .2); add(1.8, crack(), .8)
add(1.2, riser(.8), .45)
add(2.0, boom(1.4, 42), 1.1)
for h in (6.0, 8.0, 10.0, 12.0): add(h-.3, whoosh(.3), .5, -.3); add(h, boom(.7, 55), .8)
for h in (10.5, 11.0, 11.5): add(h, thud(), .9)
add(6.2, alarm(1.6), .5, .4)
for i,c in enumerate((12.7, 13.5, 14.2, 14.8, 15.25, 15.6, 15.85)): add(c, click(), .8, (-1)**i*.3)
add(15.95, boom(1.0, 38), .7)
add(17.0, click(), 1.0); add(17.0, thud(), .4)
add(20.0, rumble(4.0), .2)
add(25.6, riser(1.0), .4); add(27.0, boom(1.6, 40), 1.0); add(27.0, thud(), .6)
add(31.0, boom(2.2, 36), 1.0); add(31.0, thud(), .7); add(32.0, boom(1.4, 48), .55)
add(25.4, riser(1.6), .35)
add(9.05, boom(1.0, 40), .9); add(9.05, thud(), .8)
w = wave.open('../audio/sfx.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out / np.abs(out).max() * .9, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print('ok', np.abs(out).max())
