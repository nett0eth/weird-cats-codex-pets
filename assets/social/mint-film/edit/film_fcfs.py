# film.py : "THE DOOR IS OPEN" mint-day film (03/12/2026). 120 BPM, bar = 2 s.
# python3 film.py h|v preview t,t,.. out.jpg   |   python3 film.py h|v render out.mp4 [a b]
import os, sys, math, subprocess, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
S = '/tmp/claude-0/-home-user/95c0901b-1c93-51bb-a0fd-cb8cc09723d1/scratchpad/'
FPS = 30; DUR = 34.5
FONT = S + 'src/PixelifyWC6-Bold.ttf'
YEL = (0, 212, 255)                         # BGR of #ffd400
CYAN = (204, 217, 0)
GRN = (0, 224, 100)
INK = {'free': (0, 212, 255), 'gtd': (204, 217, 0), 'fcfs': (0, 224, 100), 'public': (255, 125, 47)}   # BGR

# ---------------- sources ----------------
_vid = {}
def frame_at(name, st):
    p = S + 'h3/' + name + '.mp4'
    if name not in _vid:
        cap = cv2.VideoCapture(p); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS) or 24
        _vid[name] = {'cap': cap, 'n': n, 'fps': fps, 'pos': -1, 'f': None, 'cache': {}}
    v = _vid[name]; i = int(np.clip(st * v['fps'], 0, v['n'] - 1))
    if i in v['cache']: return v['cache'][i]
    if i != v['pos'] + 1: v['cap'].set(cv2.CAP_PROP_POS_FRAMES, i)
    ok, f = v['cap'].read()
    if not ok: f = v['f']
    v['pos'] = i; v['f'] = f
    if len(v['cache']) > 40: v['cache'].clear()
    v['cache'][i] = f.astype(np.float32)
    return v['cache'][i]

def depurple(f):
    hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 128) & (hsv[..., 0] <= 165) & (hsv[..., 1] > 60)
    hsv[..., 0][m] = 112
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).astype(np.float32)

def cover(f, W, H, fx=.5, fy=.5, z=1.0):
    h, w = f.shape[:2]; s = max(W / w, H / h) * z; nw, nh = math.ceil(w * s), math.ceil(h * s)
    r = cv2.resize(f, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = int(np.clip(fx * nw - W / 2, 0, nw - W)); y0 = int(np.clip(fy * nh - H / 2, 0, nh - H))
    return r[y0:y0 + H, x0:x0 + W].copy(), (s, x0, y0)

# ---------------- type ----------------
_tl = {}
def text_layer(txt, size, col=(255, 255, 255), outline=None):
    k = (txt, size, col)
    if k not in _tl:
        f = ImageFont.truetype(FONT, size); bb = f.getbbox(txt); pad = int(size * .45)
        w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
        ow = outline or max(3, size // 16)
        m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); d.text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
        M = np.array(m).astype(np.float32) / 255
        O = cv2.dilate((M > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1))).astype(np.float32)
        halo = cv2.GaussianBlur(O, (0, 0), size * .16) * .55
        a = np.maximum(np.maximum(O, halo), M)
        rgb = np.zeros((h, w, 3), np.float32); rgb[:] = 0
        rgb = rgb * (1 - M[..., None]) + np.array(col[::-1][::-1], np.float32) * M[..., None]
        _tl[k] = np.dstack([rgb, a * 255])
    return _tl[k]

def paste_rgba(img, lay, cx, cy, sc=1.0, alpha=1.0):
    if sc != 1.0:
        lay = cv2.resize(lay, (max(1, int(lay.shape[1] * sc)), max(1, int(lay.shape[0] * sc))), interpolation=cv2.INTER_LINEAR)
    H, W = img.shape[:2]; h, w = lay.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = s[..., 3:4] / 255 * alpha
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + s[..., :3] * a

_logo = {}
def logo_w(w):
    w = int(w)
    if w not in _logo:
        L = np.array(Image.open(S + 'src/logo2026.png').convert('RGBA')).astype(np.float32)
        L = np.dstack([depurple(L[..., 2::-1]), L[..., 3]])
        h = int(L.shape[0] * w / L.shape[1]); _logo[w] = cv2.resize(L, (w, h), interpolation=cv2.INTER_AREA)
    return _logo[w]

def slam(img, t, t0, t1, txt, cy, size, col=(255, 255, 255), fade=.07):
    if not (t0 <= t < t1): return
    H, W = img.shape[:2]; lay = text_layer(txt, size, col); u = t - t0
    sc = 1.0 + 0.7 * max(0, 1 - u / .1) ** 2
    sh = (0.5 - np.random.default_rng(int(t * 1000)).random(2)) * 22 * max(0, 1 - u / .22)
    a = min(1, u / .04) * min(1, (t1 - t) / fade)
    paste_rgba(img, lay, W / 2 + sh[0], cy * H + sh[1], sc, a)

# ---------------- cats ----------------
IDLE = pet.IDLE
def idle_cell(t, ph): return IDLE[int((t + ph) / .16) % len(IDLE)]
_looks = {}
def cat_cell(n, t, ph):
    if n not in _looks: _looks[n] = pet.look_script(n * 7 + 3, 40, rate=.9)
    rc = pet.look_cell(_looks[n], t + ph)
    return idle_cell(t, ph) if rc == pet.FRONT else rc

# ---------------- boarding pass (code) ----------------
RB = [(58, 69, 255), (10, 159, 255), (0, 233, 255), (0, 255, 100), (219, 234, 0), (255, 125, 47)]
GATES = [('GATE 1', 'FREE MINT', 'TODAY 14:00 UTC', 'free', 'FREE', 7),
         ('GATE 2', 'GTD', 'TODAY 20:00 UTC', 'gtd', 'GTD', 9),
         ('GATE 3', 'FCFS', 'FRI 14:00 UTC', 'fcfs', 'FCFS', 10),
         ('GATE 4', 'PUBLIC', 'FRI 20:00 UTC', 'public', 'PUBLIC', 4)]
_pass = {}
def boarding(i, W):
    k = (i, W)
    if k in _pass: return _pass[k]
    w = int(W); h = int(w * .5); c = np.zeros((h, w, 4), np.float32); c[..., :3] = (20, 17, 14); c[..., 3] = 255
    b = max(6, w // 90)
    for x in range(0, w, b):
        col = RB[(x // b) % 6]; c[:b, x:x + b, :3] = col; c[-b:, x:x + b, :3] = RB[5 - (x // b) % 6]
    for y in range(0, h, b):
        col = RB[(y // b) % 6]; c[y:y + b, :b, :3] = col; c[y:y + b, -b:, :3] = RB[5 - (y // b) % 6]
    sx = int(w * .7)
    for y in range(b * 2, h - b * 2, b * 2): c[y:y + b, sx:sx + max(2, b // 2), :3] = (90, 90, 90)
    g, ph, tm, ink, word, n = GATES[i]
    base = c[..., :3].copy()
    L = logo_w(w * .26); paste_rgba(base, L, b * 3 + L.shape[1] / 2, b * 3 + L.shape[0] / 2)
    s = w / 1000
    def left(txt, size, y, col=(255, 255, 255)):
        lay = text_layer(txt, int(size * s), col, outline=2); paste_rgba(base, lay, b * 3 + lay.shape[1] / 2 - int(size * s) * .4, y)
    left('BOARDING PASS', 34, h * .30, (170, 170, 170))
    left(g, 96, h * .48, YEL)
    left(ph, 72, h * .66)
    left(tm, 56, h * .83, INK[ink])
    sub = base[:, sx:].copy()
    pet.draw(sub, n, (0, 0), (w - sx) / 2, h * .78, w / 1000 * 1.25, glow=0, shadow=.5)
    base[:, sx:] = sub
    c[..., :3] = base; _pass[k] = c
    return c

_stamp = {}
def stamp(word, ink, size):
    k = (word, size)
    if k not in _stamp:
        f = ImageFont.truetype(FONT, size); bb = f.getbbox(word); pw = bb[2] - bb[0]; ph = bb[3] - bb[1]
        pad = int(size * .35); w, h = pw + 2 * pad, ph + 2 * pad
        m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
        bw = max(4, size // 10); d.rectangle([bw, bw, w - bw, h - bw], outline=255, width=bw)
        d.text((pad - bb[0], pad - bb[1]), word, font=f, fill=255)
        M = np.array(m).astype(np.float32) / 255
        rng = np.random.default_rng(len(word)); M *= (rng.random(M.shape) > .12)          # worn rubber ink
        M = cv2.GaussianBlur(M, (0, 0), .7)
        rgb = np.zeros((h, w, 3), np.float32); rgb[:] = INK[ink]
        lay = np.dstack([rgb, M * 235])
        R = cv2.getRotationMatrix2D((w / 2, h / 2), -12, 1); lay = cv2.warpAffine(lay, R, (w, h))
        _stamp[k] = lay
    return _stamp[k]

# ---------------- shots ----------------
# plates: (t0, t1, src, src_t0, speed, zoom0, zoom1, fx, fy)
SHOTS = [
 (0.0, 3.2, 'knock', 0.0, 1.0, 1.0, 1.06, .5, .5),
 (3.2, 4.0, None),
 (4.0, 8.0, 'approach', 0.0, .75, 1.0, 1.04, .5, .55),
 (8.0, 16.0, 'gates'),
 (16.0, 18.0, 'nfts'),
 (18.0, 19.0, 'approach', 3.0, 1.0, 2.4, 2.5, .5, .42),
 (19.0, 20.0, 'knock', 4.9, 1.0, 1.25, 1.3, .5, .5),
 (20.0, 20.6, None),
 (20.6, 28.0, 'open', 0.3, .85, 1.0, 1.06, .5, .55),
 (28.0, DUR, 'end'),
]
TEXTS = [  # (t0, t1, txt, y_h, y_v, size_h, size_v, colour)
 (1.75, 3.15, "SOMEONE'S KNOCKING.", .14, .16, 100, 76, None),
 (3.35, 3.98, "IT'S YOU.", .5, .5, 150, 120, None),
 (4.0, 5.95, "THE CROSSING.", .14, .14, 120, 96, None),
 (6.0, 7.95, "MINT DAY. TODAY.", .14, .14, 110, 88, None),
 (16.05, 17.95, "IT LOOKS BACK.", .12, .1, 110, 88, None),
 (18.0, 19.95, "ROBINHOOD CHAIN.", .40, .40, 150, 104, YEL),
 (19.0, 19.95, "ONLY ON OPENSEA.", .60, .54, 96, 72, None),
 (22.6, 27.4, "FCFS IS OPEN.", .14, .15, 132, 100, GRN),
]
KNOCKS = [0.58, 1.5, 2.96, 20.25]
HITS = [4.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 19.0, 28.0]
CATS = [(9, -.31, 1.0), (4, -.15, 1.0), (10, .15, 1.0), (7, .31, 1.0)]       # (pet, x offset from door centre as frac of frame w, scale)
CATS_OPEN = [(9, -.40, .82), (4, -.27, .82), (5, -.14, .82), (8, .14, .82), (10, .27, .82), (7, .40, .82)]

def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]

def plate(s, t, W, H, V):
    _, t0, t1, src, st0, sp, z0, z1, fx, fy = (None,) + s
    u = (t - t0) / (t1 - t0); st = st0 + (t - t0) * sp
    z = z0 + (z1 - z0) * u
    z *= 1 + .04 * max(0, 1 - (t - t0) / .25) ** 2                      # punch-in on every cut
    for h0 in HITS + KNOCKS:
        if 0 <= t - h0 < .12: z *= 1 + .035 * (1 - (t - h0) / .12)
    f = depurple(frame_at(src, st))
    img, geo = cover(f, W, H, fx, fy, z)
    for k0 in KNOCKS:                                                   # knock: 3-frame shake
        if 0 <= t - k0 < .1:
            d = int(14 * (1 - (t - k0) / .1)) * (1 if int((t - k0) * 60) % 2 else -1)
            img = np.roll(img, d, axis=1)
    return img.astype(np.float32), geo, f.shape

def floor_y(V):   # the paved path in plate coords (approach keyframe 1344x768): row ~700
    return 752

def draw_cats(img, t, geo, fshape, lst, open_t=None, dz=1.0):
    s, x0, y0 = geo; fh, fw = fshape[:2]; kx = fw / 1344.0
    for j, it in enumerate(lst):
        n, dx = it[0], it[1]
        if img.shape[1] > img.shape[0]:
            X = (fw / 2 + dx * fw * dz) * s - x0; Y = floor_y(0) * kx * s - y0; sc = 1.55 * kx * s * dz * (it[2] if len(it) > 2 else 1)
        else:
            Wv, Hv = img.shape[1], img.shape[0]; X = Wv * (.5 + dx * 1.2); Y = Hv * .885; sc = 1.32
        ph = j * .37; rc = cat_cell(n, t, ph); hop = 0.0
        if open_t is not None:
            u = t - open_t - j * .09
            if 0 <= u < 2.4:
                rc = pet.HOP[int(u / .1) % 5] if n != 4 else idle_cell(t, ph); hop = abs(math.sin(u / .6 * math.pi)) * 26 * sc
        tint = pet.scene_tint(img, X, Y, sc, .15)
        pet.draw(img, n, rc, X, Y, sc, hop=hop, tint=tint, glow=0.0, shadow=.7)

def nft_grid(img, t, W, H, V):
    img[:] = (15, 13, 12)
    ids = [40, 100, 56, 82] if not V else [40, 100, 56, 82]
    u = t - 16.0
    for i, n in enumerate(ids):
        g = nft(n); fr = g[int((u * 1.0 + i * 2.5) * 1) % len(g)]       # head turn: 1 GIF frame per second like the PFP loop
        if V: sz = int(W * .44); cx = W * (.28 if i % 2 == 0 else .72); cy = H * (.36 if i < 2 else .62)
        else: sz = int(W * .225); cx = W * (.135 + .243 * i); cy = H * .56
        pop = max(0, 1 - (u - i * .12) / .15) ** 2 if u >= i * .12 else None
        if pop is None: continue
        f = cv2.resize(fr, (sz, sz), interpolation=cv2.INTER_NEAREST); lay = np.dstack([f, np.full(f.shape[:2], 255, np.float32)])
        paste_rgba(img, lay, cx, cy, 1 + .35 * pop)

_nft = {}
def nft(n):
    if n not in _nft:
        im = Image.open(S + f'src/nft/{n}.gif'); fr = []
        for i in range(im.n_frames):
            im.seek(i); fr.append(cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR).astype(np.float32))
        _nft[n] = fr
    return _nft[n]

import passes
_pc = {}
def pass_layers(i, pw):
    k = (i, int(pw))
    if k not in _pc:
        c = passes.card(i); s = pw / c.shape[1]
        cs = cv2.resize(c, (int(c.shape[1] * s), int(c.shape[0] * s)), interpolation=cv2.INTER_AREA)
        st = passes.stamp(i); ss = cv2.resize(st, (max(1, int(st.shape[1] * s)), max(1, int(st.shape[0] * s))), interpolation=cv2.INTER_AREA)
        _pc[k] = (cs, ss, passes.SLOT[0] * s, passes.SLOT[1] * s)
    return _pc[k]

def gates(img, t, W, H, V):
    i = min(3, int((t - 8.0) / 2)); u = t - 8.0 - i * 2
    bg, _ = cover(depurple(frame_at('approach', 1.0 + u * .5)), W, H, .5, .5, 1.25 + .03 * u)
    img[:] = cv2.GaussianBlur(bg, (0, 0), 6) * .35
    pw = W * (.66 if not V else 1.0); cs, ss, sx, sy = pass_layers(i, pw)
    yy = H * (.57 if not V else .5)
    hit = max(0, 1 - (u - .5) / .14) if u >= .5 else 0                 # the stamp hit shakes the card
    k = 1 + .22 * max(0, 1 - u / .12) ** 2 + .015 * hit
    sh = (0.5 - np.random.default_rng(int(t * 1000)).random(2)) * (18 * max(0, 1 - u / .2) + 12 * hit)
    cx, cy = W / 2 + sh[0], yy + sh[1]
    paste_rgba(img, cs, cx, cy, k)
    if u >= .5:                                                         # rubber stamp lands in the STAMP slot on the half bar
        v = u - .5; x = cx + (sx - cs.shape[1] / 2) * k; y = cy + (sy - cs.shape[0] / 2) * k
        paste_rgba(img, ss, x, y, k * (1 + .9 * max(0, 1 - v / .08) ** 2), min(1, v / .03))
    if V:                                                               # phone: the key facts again, big, under the pass
        g = GATES[i]; v = u - .15
        if v >= 0:
            paste_rgba(img, text_layer(g[1] + '.', 104), W / 2, H * .68, 1 + .5 * max(0, 1 - v / .1) ** 2)
            paste_rgba(img, text_layer(g[2].replace('TODAY', 'THU' if i < 2 else 'FRI').replace('FRI', 'FRI') if False else g[2], 68, INK[g[3]]), W / 2, H * .76, 1 + .4 * max(0, 1 - (v - .1) / .1) ** 2 if v > .1 else 1.4, min(1, max(0, (v - .05) / .05)))
    n = 4; dw = W * (.035 if not V else .06); gap = dw * 1.8; x0 = W / 2 - gap * 1.5; y = H * (.15 if not V else .27)
    for j in range(n):
        col = INK[GATES[j][3]] if j <= i else (60, 60, 60)
        x = x0 + j * gap; cv2.rectangle(img, (int(x - dw / 2), int(y - dw * .7)), (int(x + dw / 2), int(y + dw * .7)), col, -1 if j <= i else max(2, int(dw / 10)))
        if j == i and u < .2: cv2.rectangle(img, (int(x - dw / 2) - 6, int(y - dw * .7) - 6), (int(x + dw / 2) + 6, int(y + dw * .7) + 6), (255, 255, 255), 3)

def end_card(img, t, W, H, V):
    u = t - 28.0
    img[:] = 255 * max(0, 1 - u / .4) ** 2
    L = logo_w(W * (.62 if not V else .86)); paste_rgba(img, L, W / 2, H * (.40 if not V else .42), 1 + .45 * max(0, 1 - u / .12) ** 2)
    if u > .7: paste_rgba(img, text_layer('MINT DAY. TODAY.', 104 if not V else 84), W / 2, H * (.60 if not V else .55), 1 + .5 * max(0, 1 - (u - .7) / .12) ** 2)
    if u > 1.4: paste_rgba(img, text_layer('FREE MINT 14:00 UTC', 64 if not V else 56, YEL), W / 2, H * (.71 if not V else .62), 1 + .4 * max(0, 1 - (u - 1.4) / .12) ** 2)
    if u > 2.0: paste_rgba(img, text_layer('ONLY ON OPENSEA', 56 if not V else 52, (210, 210, 210)), W / 2, H * (.80 if not V else .675), 1.0, min(1, (u - 2.0) / .2))
    if t > 32.4: img *= max(0, (34.2 - t) / 1.8) ** 1.3

def render(t, V):
    W, H = (1080, 1920) if V else (1920, 1080)
    s = shot_at(t); img = np.zeros((H, W, 3), np.float32)
    if s[2] is None: pass
    elif s[2] == 'gates': gates(img, t, W, H, V)
    elif s[2] == 'nfts': nft_grid(img, t, W, H, V)
    elif s[2] == 'end': end_card(img, t, W, H, V)
    else:
        img, geo, fs = plate(s, t, W, H, V)
        if s[2] == 'approach' and s[0] == 4.0: draw_cats(img, t, geo, fs, CATS, dz=1 + .045 * (t - 4.0))
        if s[2] == 'open': draw_cats(img, t, geo, fs, CATS if V else CATS_OPEN, open_t=22.0)
    if t < .35: img *= t / .35
    if s[2] == 'open' and t > 26.6: img += (255 - img) * min(1, ((t - 26.6) / 1.4) ** 2)     # the light swallows the frame
    for k0 in KNOCKS[:3]:
        if 0 <= t - k0 < .15 and s[2] == 'knock': img *= 1 + .25 * (1 - (t - k0) / .15)
    for (a, b, txt, yh, yv, sh_, sv, col) in TEXTS:
        slam(img, t, a, b, txt, yv if V else yh, sv if V else sh_, col or (255, 255, 255))
    for h0, k in ((4.0, .55), (18.0, .3)):
        if 0 <= t - h0 < .12: img += (255 - img) * k * (1 - (t - h0) / .12)
    if s[2] not in (None, 'end') and t >= 4.0:                         # watermark: new logo top-left
        L = logo_w(W * (.15 if not V else .26)); m = int(W * .022)
        paste_rgba(img, L, m + L.shape[1] / 2, m + L.shape[0] / 2, 1.0, .9)
    return img

if __name__ == '__main__':
    V = sys.argv[1] == 'v'; W, H = (1080, 1920) if V else (1920, 1080)
    if sys.argv[2] == 'preview':
        ts = [float(x) for x in sys.argv[3].split(',')]; tiles = []; dv = 3
        for t in ts:
            im = np.clip(render(t, V), 0, 255).astype(np.uint8); im = cv2.resize(im, (W // dv, H // dv), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{t:.2f}", (6, H // dv - 10), 0, .7, (0, 255, 255), 2); tiles.append(im)
        cols = 4 if not V else 6
        while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[4], np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [1, 85]); sys.exit()
    out = sys.argv[3]; a = int(sys.argv[4]) if len(sys.argv) > 4 else 0; b = int(sys.argv[5]) if len(sys.argv) > 5 else int(DUR * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS, V), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
