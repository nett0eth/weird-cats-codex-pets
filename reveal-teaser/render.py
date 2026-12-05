import json, math, random, sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = '/home/user/wc/reveal-1011'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/work/frames'
ONLY = [float(a) for a in sys.argv[2:]]  # optional list of times to render as stills
W, H, FPS = 1920, 1080, 30
DUR = 29.0
CHAR = (12, 13, 15)
BUILD = {b['id']: b for b in json.load(open(f'{R}/tools/build.json'))}
FLAG = set(sum(json.load(open('/home/user/v7/reveal-1011-v7/flags.json')).values(), [])) | {754}

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- cats
class Cat:
    def __init__(self, cid):
        self.id = cid
        self.soft = cid <= 28   # canon 1/1: v6 strip (soft original art), scaled smoothly
        src = f'{R}/strips/{cid}.png' if self.soft else f'/home/user/v7/reveal-1011-v7/strips/{cid}.png'
        st = np.array(Image.open(src).convert('RGBA'))
        w = st.shape[0]; self.w = w
        self.fr = [st[:, k * w:(k + 1) * w] for k in range(9)]
        a = np.zeros((w, w), bool)
        for f in self.fr: a |= f[:, :, 3] > 0
        ys, xs = np.where(a)
        self.bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        b = BUILD[cid]; self.bg = hexrgb(b['bg'])
        self.hx, self.hy = b['hx'] * w, b['hy'] * w
        self._big = {}; self._tile = {}
    def sprite2x(self, f):  # cropped frame, nearest x2 (crisp source for smooth scaling)
        if f not in self._big:
            x0, y0, x1, y1 = self.bb
            c = self.fr[f][y0:y1, x0:x1]
            self._big[f] = c
        return self._big[f]
    def tile(self, f, res):  # full token tile, bg composited, RGB
        k = (f, res)
        if k not in self._tile:
            fr = self.fr[f].astype(np.float32)
            a = fr[:, :, 3:] / 255
            t = fr[:, :, :3] * a + np.array(self.bg, np.float32) * (1 - a)
            t = t.astype(np.uint8)
            if res != self.w:
                t = cv2.resize(t, (res, res), interpolation=cv2.INTER_AREA if res < self.w else cv2.INTER_NEAREST)
            self._tile[k] = t
        return self._tile[k]

CATS = {}
def cat(i):
    if i not in CATS: CATS[i] = Cat(i)
    return CATS[i]

def look(state, key, head, cur, size):
    """viewer.js logic: dead zone, 8 sectors, 30 deg hysteresis, front when no cursor"""
    f = state.get(key, 0)
    if cur is None: state[key] = 0; return 0
    dx, dy = cur[0] - head[0], cur[1] - head[1]
    d = math.hypot(dx, dy)
    if d < max(36, size * 0.09): state[key] = 0; return 0
    a = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
    if f > 0:
        c = (f - 1) * 45; off = abs(((a - c + 540) % 360) - 180)
        if off < 30: return f
    f = 1 + int(round(a / 45)) % 8
    state[key] = f; return f

# ---------------------------------------------------------------- drawing helpers
def blit_rgba(cv, spr, x, y, alpha=1.0):
    h, w = spr.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = s[:, :, 3:] / 255 * alpha
    cv[y0:y1, x0:x1] = cv[y0:y1, x0:x1] * (1 - a) + s[:, :, :3] * a

def blit_rgb(cv, t, x, y):
    h, w = t.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    cv[y0:y1, x0:x1] = t[y0 - y:y1 - y, x0 - x:x1 - x]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.75)) ** 2, 0, 1))[..., None]

def backdrop(col, light=1.0, spot=None):
    c = np.array(col, np.float32)
    cv = np.empty((H, W, 3), np.float32); cv[:] = c
    if spot is not None:  # soft light behind cat
        sx, sy = spot
        g = np.exp(-(((XX - sx) / 700) ** 2 + ((YY - sy) / 520) ** 2))[..., None]
        cv = cv * (0.78 + 0.32 * g)
    cv = cv * VIG * light
    return cv

def shadow(cv, cx, fy, wid, strength=0.45):
    g = np.exp(-(((XX - cx) / (wid * 0.5)) ** 2 + ((YY - fy) / (wid * 0.07)) ** 2))[..., None]
    cv *= (1 - strength * g)

# cursor bitmap (classic arrow), 1 = white, 2 = black
ARROW = ["2", "22", "212", "2112", "21112", "211112", "2111112", "21111112", "211111112", "2111111112",
         "21111122222", "2112112", "212 2112", "22  2112", "2    2112", "     2112", "      22"]
def make_cursor(px=5):
    hgt = len(ARROW); wid = max(len(r) for r in ARROW)
    im = np.zeros((hgt * px, wid * px, 4), np.uint8)
    for y, r in enumerate(ARROW):
        for x, ch in enumerate(r):
            if ch == '1': im[y * px:(y + 1) * px, x * px:(x + 1) * px] = (255, 255, 255, 255)
            if ch == '2': im[y * px:(y + 1) * px, x * px:(x + 1) * px] = (0, 0, 0, 255)
    pil = Image.fromarray(im); glow = pil.split()[3].filter(ImageFilter.GaussianBlur(10))
    g = Image.new('RGBA', pil.size, (255, 255, 255, 0)); g.putalpha(glow.point(lambda v: int(v * 0.35)))
    pad = 24; out = Image.new('RGBA', (pil.width + 2 * pad, pil.height + 2 * pad))
    gg = Image.new('RGBA', out.size); gg.paste(g, (pad, pad)); gg = gg.filter(ImageFilter.GaussianBlur(8))
    out.alpha_composite(gg); out.alpha_composite(pil, (pad, pad))
    return np.array(out), pad
CURSOR, CPAD = make_cursor(5)

def draw_cursor(cv, p):
    if p is None: return
    blit_rgba(cv, CURSOR, int(p[0]) - CPAD, int(p[1]) - CPAD)

FONT = '/home/user/work/fonts/ps2p.ttf'
_txt = {}
def text_sprite(s, size):
    k = (s, size)
    if k in _txt: return _txt[k]
    f = ImageFont.truetype(FONT, size)
    sw = max(4, size // 9)
    bb = f.getbbox(s, stroke_width=sw)
    pad = size
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad))
    d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), s, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    # soft halo + soft shadow
    a = im.split()[3]
    halo = Image.new('RGBA', im.size, (255, 255, 255, 0)); halo.putalpha(a.filter(ImageFilter.GaussianBlur(size * 0.35)).point(lambda v: int(v * 0.40)))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(size * 0.2)).point(lambda v: int(v * 0.7)))
    out = Image.new('RGBA', im.size); out.alpha_composite(halo); out.alpha_composite(sh, (0, size // 10)); out.alpha_composite(im)
    _txt[k] = np.array(out); return _txt[k]

def slam(cv, s, size, cx, cy, t0, t, seed=0):
    """Fight Club slam: zoom from big, quick settle, shake"""
    dt = t - t0
    if dt < 0: return
    k = min(1, dt / 0.13); e = 1 - (1 - k) ** 3
    sc = 1.7 - 0.7 * e
    sp = text_sprite(s, size)
    if sc != 1:
        sp = cv2.resize(sp, (int(sp.shape[1] * sc), int(sp.shape[0] * sc)), interpolation=cv2.INTER_LINEAR)
    rnd = random.Random(int(t * FPS) * 7 + seed)
    amp = 18 * max(0, 1 - dt / 0.3)
    ox, oy = rnd.uniform(-amp, amp), rnd.uniform(-amp, amp)
    blit_rgba(cv, sp, int(cx - sp.shape[1] / 2 + ox), int(cy - sp.shape[0] / 2 + oy), alpha=min(1, dt / 0.05 + 0.2))

logo = Image.open('/home/user/work/logo.png').convert('RGBA')
bb = logo.split()[3].getbbox(); logo = logo.crop(bb)
LW = 300; logo = logo.resize((LW, int(logo.height * LW / logo.width)), Image.LANCZOS)
LOGO = np.array(logo)
def watermark(cv): blit_rgba(cv, LOGO, 44, 36, 0.92)

# ---------------------------------------------------------------- path helpers
def path(keys, t):
    """catmull-rom through (t,x,y) keys"""
    if t <= keys[0][0]: return keys[0][1:]
    if t >= keys[-1][0]: return keys[-1][1:]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    p0 = keys[max(0, i - 1)]; p1 = keys[i]; p2 = keys[i + 1]; p3 = keys[min(len(keys) - 1, i + 2)]
    u = (t - p1[0]) / (p2[0] - p1[0])
    def cr(a, b, c, d): return 0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
    return (cr(p0[1], p1[1], p2[1], p3[1]), cr(p0[2], p1[2], p2[2], p3[2]))

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

# ---------------------------------------------------------------- single-cat shot
STATE = {}
def single(t, t0, t1, cid, fx, fy, hgt, keys, light=None, push=0.06, key=None):
    """cat with feet centre at (fx,fy), cat height hgt px, cursor keys relative to shot time"""
    c = cat(cid); u = (t - t0) / (t1 - t0)
    zoom = 1; breath = 1
    cur = path(keys, t - t0) if keys else None
    x0, y0, x1, y1 = c.bb
    s = hgt / (y1 - y0) if c.soft else max(1, round(hgt / (y1 - y0)))
    fx = fx + int(round(push * 300 * (ease(u) - 0.5)))   # slow camera drift, whole pixels only
    # head point on screen (feet anchor = bottom centre of bbox)
    def to_screen(px, py):
        return (W / 2 + (fx - W / 2) * zoom + (px - (x0 + x1) / 2) * s,
                H / 2 + (fy - H / 2) * zoom - (y1 - py) * s * breath)
    head = to_screen(c.hx, c.hy)
    f = look(STATE, key or (cid, t0), head, cur, c.w * s)
    lt = 1.0 if light is None else light(t - t0)
    sfx, sfy = to_screen((x0 + x1) / 2, y1)
    cv = backdrop(c.bg, lt, spot=(sfx, sfy - hgt * 0.5))
    shadow(cv, sfx, sfy - 4 * s / 2, (x1 - x0) * s * 0.9)
    spr = c.sprite2x(f)
    big = upsoft(spr, s) if c.soft else np.repeat(np.repeat(spr, s, 0), s, 1)
    sh, sw = big.shape[:2]
    if lt < 1: big = big.copy(); big[:, :, :3] = (big[:, :, :3] * lt).astype(np.uint8)
    blit_rgba(cv, big, int(sfx - sw / 2), int(sfy - sh))
    return cv, cur

def upsoft(spr, s):
    f = spr.astype(np.float32); a = f[..., 3:] / 255
    pm = np.concatenate([f[..., :3] * a, f[..., 3:]], -1)
    big = cv2.resize(pm, (int(spr.shape[1] * s), int(spr.shape[0] * s)), interpolation=cv2.INTER_CUBIC)
    al = np.clip(big[..., 3:], 0, 255); rgb = np.clip(big[..., :3] / np.maximum(al / 255, 1e-3), 0, 255)
    return np.concatenate([rgb, al], -1).astype(np.uint8)

def common_s(ids, hgt):
    return max(1, min(round(hgt / (cat(i).bb[3] - cat(i).bb[1])) for i in ids))

def triptych(t, t0, t1, ids, keys):
    cur = path(keys, t - t0)
    S_ = common_s(ids, 760)
    cv = np.zeros((H, W, 3), np.float32)
    pw = W // 3
    for k, cid in enumerate(ids):
        c = cat(cid); x0, y0, x1, y1 = c.bb
        s = S_
        fx = pw * k + pw / 2; fy = 1000
        head = (fx + (c.hx - (x0 + x1) / 2) * s, fy - (y1 - c.hy) * s)
        f = look(STATE, ('tri', k, t0), head, cur, c.w * s)
        sub = backdrop(c.bg, 1, spot=(fx, fy - 400))[:, :pw] if False else None
        panel = np.empty((H, pw, 3), np.float32); panel[:] = c.bg
        g = np.exp(-(((XX[:, :pw] - pw / 2) / 420) ** 2 + ((YY[:, :pw] - 600) / 520) ** 2))[..., None]
        panel = panel * (0.72 + 0.35 * g)
        cv[:, pw * k:pw * (k + 1)] = panel
        sw, sh = int((x1 - x0) * s), int((y1 - y0) * s)
        big = np.repeat(np.repeat(c.sprite2x(f), s, 0), s, 1)
        shadow(cv, fx, fy - 2, sw * 0.9)
        blit_rgba(cv, big, int(fx - sw / 2), int(fy - sh))
    cv[:, pw - 3:pw + 3] = CHAR; cv[:, 2 * pw - 3:2 * pw + 3] = CHAR
    return cv * VIG, cur

# ---------------------------------------------------------------- wall
random.seed(11)
COLS, ROWS = 30, 17
pool = [i for i in range(29, 1012) if i not in FLAG]
random.shuffle(pool)
HERO = [79, 674, 921, 126, 50, 893, 332, 730, 273, 108, 752, 235, 686, 650, 333, 497]
WALL = []
rest = [i for i in pool if i not in HERO]
for r in range(ROWS):
    row = []
    for c_ in range(COLS): row.append(rest.pop())
    WALL.append(row)
# heroes around the centre
cpos = [(8, 14), (8, 15), (7, 14), (7, 15), (9, 14), (9, 15), (8, 13), (8, 16), (7, 13), (7, 16), (9, 13), (9, 16), (6, 14), (6, 15), (10, 14), (10, 15)]
for (r, c_), h in zip(cpos, HERO): WALL[r][c_] = h
GAP = 0.05

def wall(t, cx, cy, z, cur, front=False, key='w'):
    """camera centre (cx,cy) in tile units (tile k spans [k,k+1)), z = px per tile"""
    cv = np.empty((H, W, 3), np.float32); cv[:] = CHAR
    S = int(round(z * (1 - GAP)))
    if S < 4: return cv
    res = None
    c0 = max(0, int(cx - W / 2 / z) - 1); c1 = min(COLS, int(cx + W / 2 / z) + 2)
    r0 = max(0, int(cy - H / 2 / z) - 1); r1 = min(ROWS, int(cy + H / 2 / z) + 2)
    for r in range(r0, r1):
        for c_ in range(c0, c1):
            cid = WALL[r][c_]; ct = cat(cid)
            x = W / 2 + (c_ + GAP / 2 - cx) * z; y = H / 2 + (r + GAP / 2 - cy) * z
            if x > W or y > H or x + S < 0 or y + S < 0: continue
            head = (x + ct.hx / ct.w * S, y + ct.hy / ct.w * S)
            f = 0 if front else look(STATE, (key, r, c_), head, cur, S)
            if front: STATE[(key, r, c_)] = 0
            kk = max(1, math.ceil(S / ct.w))
            src = ct.tile(f, ct.w)
            if kk > 1:
                key2 = (f, 'k', kk)
                if key2 not in ct._tile: ct._tile[key2] = np.repeat(np.repeat(src, kk, 0), kk, 1)
                src = ct._tile[key2]
            tl = src if src.shape[0] == S else cv2.resize(src, (S, S), interpolation=cv2.INTER_AREA)
            blit_rgb(cv, tl, int(round(x)), int(round(y)))
    return cv

# ---------------------------------------------------------------- timeline
def card(t, items):
    cv = np.empty((H, W, 3), np.float32); cv[:] = CHAR
    cv *= VIG
    for (s, size, x, y, t0) in items: slam(cv, s, size, x, y, t0, t)
    return cv

WC = (COLS / 2, ROWS / 2 + 0.0)   # wall centre in tile units
HC = (14.5 + 0.5, 8.0 + 0.5)       # hero block centre (cols 13-16, rows 6-10)

def frame(t):
    cur = None; flash = 0; shake = 0
    def hit(th, dur=0.14, amp=1.0):
        nonlocal flash
        if th <= t < th + dur: flash = max(flash, amp * (1 - (t - th) / dur))
    if t < 3.2:
        light = lambda dt: 0.55 if dt < 1.6 else 1.0
        cv, cur = single(t, 0, 3.2, 6, 600, 1050, 860, [(0, 1950, 200), (0.5, 1400, 260), (1.1, 980, 120), (1.6, 300, 180), (2.3, 260, 640), (2.8, 420, 980), (3.2, 900, 1000)], light=light, push=0.05)
        hit(1.6, 0.18, 0.8)
        if t >= 1.6: slam(cv, 'THEY SEE', 92, 1380, 440, 1.6, t); slam(cv, 'YOU', 150, 1380, 600, 1.6, t, 1)
    elif t < 4.0:
        cv, cur = single(t, 3.2, 4.0, 126, 1320, 1080, 980, [(0, 300, 1000), (0.4, 1320, 1060), (0.8, 1900, 880)], push=0.07)
    elif t < 4.8:
        cv, cur = single(t, 4.0, 4.8, 50, 960, 1750, 1750, [(0, 400, 1000), (0.3, 520, 120), (0.55, 960, 40), (0.8, 1600, 140)], push=0.05)
    elif t < 5.6:
        cv = card(t, [('MOVE', 190, W / 2, H / 2, 4.8)]); hit(4.8, 0.1, 0.5)
    elif t < 6.4:
        keys = [(k * 0.08, 960 + 430 * math.sin(k * 0.08 / 0.8 * 2 * math.pi), 560 - 380 * math.cos(k * 0.08 / 0.8 * 2 * math.pi)) for k in range(11)]
        cv, cur = single(t, 5.6, 6.4, 921, 960, 1060, 820, keys, push=0.05)
    elif t < 8.0:
        k = int((t - 6.4) / 0.4); t0 = 6.4 + k * 0.4
        spec = [(893, 640, 1060, 900, [(0, 1900, 300), (0.4, 1500, 200)]),
                (332, 1280, 1060, 900, [(0, 20, 300), (0.4, 380, 220)]),
                (730, 960, 1400, 1300, [(0, 960, 1060), (0.4, 1100, 1040)]),
                (273, 700, 1060, 940, [(0, 1900, 900), (0.2, 1500, 40), (0.4, 1300, 30)])][k]
        cv, cur = single(t, t0, t0 + 0.4, spec[0], spec[1], spec[2], spec[3], spec[4], push=0.08)
        hit(t0, 0.06, 0.25)
    elif t < 8.8:
        cv, cur = triptych(t, 8.0, 8.8, [108, 752, 235], [(0, -60, 200), (0.8, 1980, 200)])
    elif t < 9.6:
        items = [('EVERY CAT', 150, W / 2, H / 2, 8.8)] if t < 9.2 else [('LOOKS BACK', 140, W / 2, H / 2, 9.2)]
        cv = card(t, items)
    elif t < 13.6:
        u = ease((t - 9.6) / 3.6)
        z = math.exp(math.log(540) + (math.log(104) - math.log(540)) * u)
        cx = HC[0] + (WC[0] - HC[0]) * u; cy = HC[1] + (WC[1] - HC[1]) * u
        a = (t - 9.6) * 2 * math.pi / 1.6
        cur = (960 + 520 * math.sin(a), 540 + 300 * math.sin(2 * a))
        cv = wall(t, cx, cy, z, cur); hit(9.6, 0.22, 0.9)
        shake = 14 * max(0, 1 - (t - 9.6) / 0.4)
    elif t < 14.4:
        cv = card(t, [('YOU MOVE', 150, W / 2, H / 2, 13.6)] if t < 14.0 else [('THEY MOVE', 150, W / 2, H / 2, 14.0)])
    elif t < 17.6:
        u = (t - 14.4) / 3.2
        cx = 4 + 20 * u; cy = 3.5 + 8 * u; z = 200
        zz = [(0, 300, 240), (0.8, 1650, 860), (1.6, 300, 860), (2.4, 1650, 220), (3.2, 960, 540)]
        tt = t - 14.4; i = min(3, int(tt / 0.8)); lu = (tt - i * 0.8) / 0.8; lu = 1 - (1 - min(1, lu / 0.35)) ** 3
        cur = (zz[i][1] + (zz[i + 1][1] - zz[i][1]) * lu, zz[i][2] + (zz[i + 1][2] - zz[i][2]) * lu)
        cv = wall(t, cx, cy, z, cur)
        for b in (14.4, 15.2, 16.0, 16.8): hit(b, 0.06, 0.2)
    elif t < 19.2:
        k = int((t - 17.6) / 0.4); t0 = 17.6 + k * 0.4
        spec = [(686, 960, 1500, 1500, [(0, 200, 120), (0.4, 1800, 120)]),
                (650, 1300, 1060, 960, [(0, 1900, 1000), (0.4, 200, 1000)]),
                (333, 620, 1060, 960, [(0, 1700, 60), (0.4, 1800, 1000)]),
                (497, 960, 1450, 1500, [(0, 1800, 1000), (0.4, 120, 60)])][k]
        cv, cur = single(t, t0, t0 + 0.4, spec[0], spec[1], spec[2], spec[3], spec[4], push=0.1)
        hit(t0, 0.06, 0.3); shake = 8 * max(0, 1 - (t - t0) / 0.15)
    elif t < 20.0:
        z = 500 if t < 19.6 else 250
        a = (t - 19.2) * 2 * math.pi / 0.4
        cur = (960 + 600 * math.cos(a), 540 + 300 * math.sin(a))
        cv = wall(t, HC[0], HC[1], z, cur, key='w2'); hit(19.2 if t < 19.6 else 19.6, 0.06, 0.3)
    elif t < 23.6:
        u = ease((t - 20.0) / 3.0)
        z = math.exp(math.log(150) + (math.log(64.5) - math.log(150)) * u)
        tt = t - 20.0
        ang = 2 * math.pi * (0.45 * tt + 0.28 * tt * tt)   # accelerating circle
        rad = 230 + 60 * u
        cur = (960 + rad * math.sin(ang), 540 - rad * math.cos(ang))
        if t > 23.1: cur = (960 + (cur[0] - 960) * (23.6 - t) / 0.5, 540 + (cur[1] - 540) * (23.6 - t) / 0.5)
        cv = wall(t, WC[0], WC[1], z, cur)
    elif t < 24.8:
        u = (t - 23.6) / 1.2
        z = 64.5 + 14 * ease(u)
        cv = wall(t, WC[0], WC[1], z, None, front=True); hit(23.6, 0.25, 1.0)
        shake = 16 * max(0, 1 - (t - 23.6) / 0.35)
    elif t < 26.4:
        cv = card(t, [('THE REVEAL', 140, W / 2, H / 2, 24.8)] if t < 25.6 else [('MONDAY', 190, W / 2, H / 2, 25.6)])
    else:
        cv = endcard(t)
    if shake:
        rnd = random.Random(int(t * FPS))
        dx, dy = int(rnd.uniform(-shake, shake)), int(rnd.uniform(-shake, shake))
        cv = np.roll(cv, (dy, dx), (0, 1))
    if cur is not None and t < 26.4: draw_cursor(cv, cur)
    watermark(cv)
    if flash: cv = cv + (255 - cv) * flash * 0.85
    if t > DUR - 0.9: cv = cv * max(0, (DUR - t) / 0.9)
    # grain
    return np.clip(cv, 0, 255).astype(np.uint8)

END = [674, 332, 79, 921, 893]
def endcard(t):
    cv = np.empty((H, W, 3), np.float32); cv[:] = CHAR
    g = np.exp(-(((XX - 960) / 900) ** 2 + ((YY - 900) / 300) ** 2))[..., None]
    cv = cv * (1 + 1.2 * g)
    tt = t - 26.4
    # cursor over the title, then leaves -> cats look at you
    cur = path([(0, 1900, 520), (0.5, 1250, 600), (1.0, 680, 600), (1.4, 960, 580)], tt) if tt < 1.6 else None
    for k, cid in enumerate(END):
        c = cat(cid); x0, y0, x1, y1 = c.bb
        s = common_s(END, 420)
        fx = 960 + (k - 2) * 360; fy = 1030
        rise = ease((tt - 0.05 * k) / 0.35)
        fyy = fy + (1 - rise) * 420
        head = (fx + (c.hx - (x0 + x1) / 2) * s, fyy - (y1 - c.hy) * s)
        f = look(STATE, ('end', k), head, cur, c.w * s)
        sw, sh = int((x1 - x0) * s), int((y1 - y0) * s)
        big = np.repeat(np.repeat(c.sprite2x(f), s, 0), s, 1)
        shadow(cv, fx, fyy - 2, sw * 0.9, 0.5)
        blit_rgba(cv, big, int(fx - sw / 2), int(fyy - sh))
    slam(cv, 'THE REVEAL', 96, W / 2, 250, 26.4, t)
    slam(cv, 'MONDAY', 150, W / 2, 420, 26.55, t, 2)
    cv = cv * VIG
    draw_cursor(cv, cur)
    return cv

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if ONLY:
        # simulate state up to each still by rendering from shot start would be costly; just render
        for tt in ONLY:
            Image.fromarray(frame(tt)).save(f'{OUT}/still_{tt:05.2f}.png')
    else:
        a = int(os.environ.get('A', 0)); b = int(os.environ.get('B', int(DUR * FPS)))
        for n in range(a, b):
            Image.fromarray(frame(n / FPS)).save(f'{OUT}/f{n:05d}.png', compress_level=1)
