# mix.py : music (Sogni MiniMax Music 3 take beat_3, 90 -> 100 BPM) + code sound design -> ../audio/mix.wav
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt
from numpy.fft import rfft, irfft
SR = 48000; DUR = 39.6; A = '/home/user/wow/audio/'
def rd(f):
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32767; return x / np.abs(x).max()
M = rd(A + 'main.wav'); N = int(SR * DUR); t = np.arange(N) / SR; out = np.zeros((N, 2), np.float32)
rng = np.random.default_rng(3)
OFF = 7.21                                     # stretched position of a strong downbeat
def put(t0, t1, src0, g=1.0, x=None, fi=.01, fo=.03):
    x = M if x is None else x
    i0, i1 = int(t0 * SR), int(t1 * SR); s0 = int(src0 * SR); n = min(i1 - i0, len(x) - s0); seg = x[s0:s0 + n].copy() * g
    a = int(fi * SR); b = int(fo * SR); seg[:a] *= np.linspace(0, 1, a)[:, None]; seg[-b:] *= np.linspace(1, 0, b)[:, None]
    out[i0:i0 + n] += seg
# intro: the same beat heard through a wall (low-pass opening slowly), cut dead when the cursor stops
lp = sosfilt(butter(4, 260, 'low', fs=SR, output='sos'), M, axis=0); lp2 = sosfilt(butter(4, 900, 'low', fs=SR, output='sos'), M, axis=0)
put(2.4, 4.8, OFF, .8, lp, fi=.6); put(4.8, 9.6, OFF + 2.4, .75, lp2, fo=.02)
put(9.6, 24.0, OFF, 1.0, fo=.02)               # the drop
put(26.4, 34.8, OFF, 1.0, fo=.01)              # back in on WHO OWNS WHO?
def add(t0, x, g=1.0, pan=0.0):
    i = int(t0 * SR); x = x[: N - i] * g
    out[i:i + len(x), 0] += x * (1 - max(0, pan)); out[i:i + len(x), 1] += x * (1 + min(0, pan))
def env(n, a, d): tt = np.arange(n) / SR; return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / d)
def boom(dec=1.2, f0=50):
    n = int(dec * 3 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 1.5 * np.exp(-tt / .05)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, .002, dec) + rng.standard_normal(n) * env(n, .001, .05) * .3
def thud():
    n = int(.4 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 70 * tt) * env(n, .001, .07) + rng.standard_normal(n) * env(n, .0005, .02) * .5
def click():
    n = int(.2 * SR); tt = np.arange(n) / SR; return rng.standard_normal(n) * env(n, .0002, .003) + np.sin(2 * np.pi * 1900 * tt) * env(n, .0002, .006) * .6 + np.sin(2 * np.pi * 180 * tt) * env(n, .001, .03) * .5
def lpn(n, k0, k1):
    x = rng.standard_normal(n); y = np.zeros(n); c = 0.0; kk = np.linspace(k0, k1, n)
    for i in range(n): c += kk[i] * (x[i] - c); y[i] = c
    return y
def whoosh(L=.35): n = int(L * SR); a = np.sin(np.linspace(0, np.pi, n)) ** 2; return lpn(n, .02, .3) * a * 3
def riser(L):
    n = int(L * SR); tt = np.arange(n) / SR; tone = np.sin(2 * np.pi * np.cumsum(180 + 1500 * (tt / L) ** 2) / SR) * .15
    return (lpn(n, .01, .4) * 2 + tone) * (tt / L) ** 2
def heart():
    n = int(.6 * SR); tt = np.arange(n) / SR; a = np.sin(2 * np.pi * 46 * tt) * env(n, .002, .09); b = np.zeros(n); d = int(.2 * SR); b[d:] = a[:-d] * .7; return a + b
def knock():
    n = int(.5 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 95 * tt) * env(n, .001, .09) + np.sin(2 * np.pi * 420 * tt) * env(n, .0005, .025) * .5 + rng.standard_normal(n) * env(n, .0002, .006) * .6
def hum(L, f=55):
    n = int(L * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.01 * tt) + .2 * np.sin(2 * np.pi * f * 3.02 * tt)) * np.sin(np.linspace(0, np.pi, n)) ** .4
def printer(L):
    n = int(L * SR); x = np.zeros(n)
    for k in range(int(L / .075)):
        i = int(k * .075 * SR); c = click()[:int(.05 * SR)] * (0.6 + .4 * (k % 4 == 0)); x[i:i + len(c)] += c[: n - i]
    return x
def bell(f0=587.3, dec=2.0):
    n = int(dec * 3 * SR); tt = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f0 * m * tt) * a for m, a in ((1, .6), (2.01, .3), (3.0, .18), (4.2, .08))) * env(n, .003, dec)
def crash(g, dec):
    n = int(dec * 3 * SR); x = rng.standard_normal(n); return np.diff(x, prepend=0) * np.exp(-np.arange(n) / SR / dec) * g
# --- v3 act 1: the District in the rain, the beat heard through the walls
def rainbed(L):
    n = int(L * SR); x = rng.standard_normal(n); hp = sosfilt(butter(2, [1500, 9000], 'band', fs=SR, output='sos'), x)
    return hp * (np.sin(np.linspace(0, np.pi, n)) ** .3)
add(0.0, rainbed(9.8), .16, .2); add(0.0, rainbed(9.8)[::-1].copy(), .16, -.2)
add(0.0, hum(4.8, 49), .2); add(0.0, boom(1.6, 40), .7)
add(2.4, thud(), .6); add(2.2, whoosh(.3), .4)
for c in (4.8, 5.4, 6.0, 6.6): add(c - .2, whoosh(.25), .5, (-1) ** int(c * 10) * .3); add(c, click(), .5)
add(7.2, thud(), .7); add(7.3, knock(), .5); add(8.3, thud(), .9)
add(8.4, riser(1.2), .6)
# --- v3 act 2: meet the Weirdos, the cats disagree
add(9.6, boom(1.3, 42), 1.0); add(9.6, thud(), .8); add(9.6, crash(.2, .9))
for c in (12.0, 14.4): add(c - .25, whoosh(.3), .5); add(c, boom(.7, 55), .6)
add(16.8, thud(), .7); add(16.6, whoosh(.3), .5)
for c in (17.4, 18.0, 18.6): add(c, click(), .4, .3)
add(19.2, boom(.8, 50), .7); add(20.6, whoosh(.5), .5)
add(21.6, thud(), .7)
for c in (22.3, 22.55): add(c - .12, whoosh(.14), .4)
add(21.8, riser(1.0), .5); add(22.8, boom(1.4, 40), 1.0); add(22.8, crash(.2, .8))
# --- act 3 : silence, heartbeat, then the question
for c in (24.25, 25.0, 25.75): add(c, heart(), 1.3)
add(24.0, hum(2.4, 55), .12); add(25.4, riser(1.0), .5)
add(26.4, boom(1.6, 38), 1.1); add(26.4, thud(), .8); add(26.4, crash(.22, 1.0))
for c in (27.2, 28.0, 28.8, 29.6): add(c - .15, whoosh(.3), .35, .3 * (-1) ** int(c * 5))
add(30.0, boom(1.0, 50), .6); add(30.0, bell(587.3, 1.6), .25); add(32.4, bell(440, 1.6), .22); add(32.4, thud(), .5)
add(34.2, riser(.6), .4)
# --- end card: last beat rings out through a long reverb, low pad, final hit on GET CHOSEN
i0 = int(34.8 * SR); src = out[i0 - int(.6 * SR):i0].copy()
L = int(5 * SR); ir = rng.standard_normal(L) * np.exp(-np.arange(L) / SR / 1.3); ir /= np.sqrt((ir ** 2).sum())
def conv(x, h): n = len(x) + len(h); n2 = 1 << (n - 1).bit_length(); return irfft(rfft(x, n2) * rfft(h, n2), n2)[:n]
for ch in (0, 1):
    y = conv(src[:, ch], ir) * 1.3; y = y[int(.6 * SR):]; e = min(len(y), N - i0); out[i0:i0 + e, ch] += y[:e]
add(34.8, boom(2.0, 36), 1.1); add(34.8, crash(.15, 1.4))
tt = t - 34.8; pe = np.clip(tt / .4, 0, 1) * np.clip(1 - (tt - 1.2) / 3.6, 0, 1) ** 1.3 * (tt >= 0)
pad = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in ((73.42, .5, 0), (146.83, .35, 1), (174.61, .3, 2), (220.0, .25, 3), (293.66, .15, 4)))    # D minor
out += (pad * pe * .3)[:, None]
for j, c in enumerate((35.5, 35.75, 36.0, 36.25, 36.5)): add(c, click(), .35, -.5 + j * .25)       # heads following the cursor
add(37.3, boom(1.6, 40), 1.0); add(37.3, thud(), .8); add(37.3, bell(293.66, 1.8), .2)
out = np.tanh(out * 1.05) * .92
fo = np.ones(N); k = t > DUR - 1.0; fo[k] = (DUR - t[k]) / 1.0; out *= fo[:, None]
w = wave.open(A + 'mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print('peak', np.abs(out).max())
