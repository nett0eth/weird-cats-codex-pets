exec(open('/home/user/cv/mlib4.py').read())
# --- 0-2 intro: filtered arp + soft kicks + riser
t = 0; k = 0
while t < 1.95:
    c = CH[chord(t)]; seq = [c[0], c[1], c[2], c[1] + 12, c[2], c[0] + 12, c[1], c[2] + 12]
    x = sq(hz(seq[k % 8] + 12), B / 4 * .8, .25) * env(B / 4 * .8, .002, .07); add(mus, lp(x, 900 + 2600 * t), t, .17); k += 1; t += B / 4
for bt in range(4): add(drums, K, bt * B, .55)
add(mus, riser(1.4), .6, .35)
for j in range(8): add(drums, SN, 1.5 + j * B / 8, .2 + .05 * j)
# --- 2 DROP -> 10
groove(2, 10, True, None)
add(drums, CR, 2, .6)
for (bt, m, L) in LEAD:
    tt = 4 + bt * B
    if tt < 10: add(mus, (sq(hz(m), L * B) * .6 + tri(hz(m), L * B) * .4) * env(L * B, .005, L * B * .7), tt, .11)
# --- 10 error: half-time, dark
for j in range(6):
    tt = 10 + j * B; add(drums, K, tt, 1.0 if j % 2 == 0 else .6); kicks.append(tt)
    if j % 2 == 1: add(drums, SN, tt, .5)
add(mus, lp(saw(hz(33), 3.0), 260) * env(3.0, .01, 1.6), 10, .55)
for tt in np.arange(10, 13, B / 2): add(drums, HH, tt, .1)
# --- 13 waiting: break + riser
for tt in np.arange(13, 15.5, B / 4): add(drums, hat(.02), tt, .09)
t = 13; k = 0
while t < 15.45:
    c = CH[1]; seq = [c[0], c[2], c[1] + 12, c[2]]
    add(mus, lp(sq(hz(seq[k % 4] + 12), B / 4 * .8, .25) * env(B / 4 * .8, .002, .06), 1400), t, .12); k += 1; t += B / 4
add(mus, riser(1.8), 13.7, .32)
for j in range(8): add(drums, SN, 15.0 + j * B / 8, .18 + .05 * j)
# --- 15.5 re-drop -> 37.5 (lead on)
groove(15.5, 37.5, True, LEAD)
for tt in (15.5, 21.0, 26.6, 30.6, 35.0): add(drums, CR, tt, .55)
# --- 37.5 final hit
add(drums, K, 37.5, 1.0); add(drums, CR, 37.5, .7); kicks.append(37.5)
for m in (45, 57, 60, 64, 69, 76):
    L = 3.4; x = (saw(hz(m), L) + saw(hz(m) * 1.006, L)) * .5; add(mus, lp(x, 2400) * env(L, .005, 1.1), 37.5, .12)
duck = np.ones(n)
for kt in kicks:
    i = int(kt * SR); L = int(.22 * SR)
    if i < n: seg = np.minimum(duck[i:i + L], (.35 + .65 * np.linspace(0, 1, L) ** 1.5)[:max(0, min(L, n - i))]); duck[i:i + len(seg)] = seg
mus *= duck
# --- sfx
def err():
    t = np.arange(int(.5 * SR)) / SR; x = sq(110, .5, .5) * .5 + sq(116.5, .5, .5) * .5
    return lp(x, 1800) * np.exp(-t / .25)
def okchime():
    out = np.zeros(int(.9 * SR))
    for k, m in enumerate((79, 83, 86, 91)):
        t = np.arange(int(.6 * SR)) / SR; x = (sq(hz(m), .6, .25) * .5 + np.sin(2 * np.pi * hz(m) * t) * .5) * np.exp(-t / .16); i = int(k * .07 * SR); out[i:i + len(x)] += x
    return out
def thud():
    t = np.arange(int(.4 * SR)) / SR; f = 40 + 90 * np.exp(-t / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12) + lp(rng.standard_normal(len(t)), 600) * np.exp(-t / .04) * .5
sfx = buf(); EV = json.load(open('/home/user/cv/events4.json'))
for tt in EV['key']: add(sfx, tick(3000 + rng.integers(-400, 400), .006), tt, .32)
for tt in EV['whoosh']: add(sfx, whoosh(.35, True), tt - .3, .5)
for tt in EV['boom']: add(sfx, boom(), tt, .7)
for tt in EV['pop']: add(sfx, pop(480 + rng.integers(0, 260)), tt, .5)
for tt in EV['thud']: add(sfx, thud(), tt, .8)
for tt in EV['err']: add(sfx, err(), tt, .45)
for tt in EV['ok']: add(sfx, okchime(), tt, .3)
for tt in EV['hit']: add(sfx, boom(), tt, .45)
def rev(x, mix=.18):
    out = x.copy()
    for d, g in ((.031, .5), (.047, .4), (.071, .3), (.113, .22), (.19, .15), (.31, .1)):
        i = int(d * SR); out[i:] += x[:-i] * g * mix * 2
    return out
Lc = drums * .8 + rev(mus, .2) + rev(sfx, .22); Rc = drums * .8 + rev(mus, .2) + rev(sfx, .22)
d = int(.011 * SR); Rc[d:] += mus[:-d] * .25; Lc += mus * .25
st = np.stack([Lc, Rc], 1)
g = np.ones(n); g[:int(1.95 * SR)] = .5; g[int(10 * SR):int(13 * SR)] = .85
g = np.convolve(g, np.ones(300) / 300, 'same'); st *= g[:, None]
fade = np.ones(n); f0 = int(39.8 * SR); fade[f0:] = np.linspace(1, 0, n - f0) ** 2; st *= fade[:, None]
st = np.tanh(st * .9) / np.max(np.abs(np.tanh(st * .9))) * .7
wavfile.write('/home/user/cv/audio4.wav', SR, (st * 32767).astype(np.int16)); print('ok')
