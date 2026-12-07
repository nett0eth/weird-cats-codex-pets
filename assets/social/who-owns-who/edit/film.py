# film.py : "WHO OWNS WHO?" lore film (07/12/2026). 100 BPM, bar = 2.4 s.
# python3 film.py preview t,t,.. out.jpg   |   python3 film.py render out.mp4 [a b]
import os, sys, math, subprocess, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
from base import *
W, H = 1920, 1080
DUR = 39.6
BAR = 2.4
CHAR = np.array([15, 13, 12], np.float32)
G = json.load(open(S + 'edit/geo.json')) if os.path.exists(S + 'edit/geo.json') else {}

# ---------------- look logic (site: head follows the cursor) ----------------
def look_idx(px, py, cx, cy):
    """cell index 0..15 clockwise from up for a cursor at (cx,cy) seen from a head at (px,py); None = front"""
    dx, dy = cx - px, cy - py
    if math.hypot(dx, dy) < 40: return None
    a = math.degrees(math.atan2(dx, -dy)) % 360
    i = int(round(a / 22.5)) % 16
    if i in (13, 14, 15): i = 12
    if i in (0, 1): i = 2
    return i

class Head:
    """walks one look cell at a time toward the target, like the site. state is recomputed from t0 so frames are independent."""
    def __init__(s, n, path, t0, lag=0.0, step=1 / 14, start=None):
        s.n, s.path, s.t0, s.lag, s.step, s.start = n, path, t0, lag, step, start
        s.cache = {}
    def cell(s, t, px, py):
        k = int(round((t - s.t0) / s.step))
        pos = s.start if s.start is not None else 8        # 8 = down/front-ish
        for j in range(0, k + 1):
            tt = s.t0 + j * s.step - s.lag
            c = s.path(max(tt, s.t0))
            tg = look_idx(px, py, c[0], c[1]) if c is not None else None
            tgi = 8 if tg is None else tg
            if pos != tgi: pos += 1 if tgi > pos else -1
            fr = tg is None and pos == 8
        return pet.FRONT if fr else pet.LOOK[pos]

IDLE = pet.IDLE
def idle(t, ph=0): return IDLE[int((t + ph) / .16) % len(IDLE)]

# ---------------- pixel cursor ----------------
_CUR = ["X          ", "XX         ", "XoX        ", "XooX       ", "XoooX      ", "XooooX     ", "XoooooX    ", "XooooooX   ", "XoooooooX  ",
        "XooooooooX ", "XoooooXXXXX", "XooXooX    ", "XoX XooX   ", "XX  XooX   ", "X    XooX  ", "     XooX  ", "      XX   "]
def cursor(img, x, y, k=6, alpha=1.0):
    h, w = len(_CUR), len(_CUR[0]); c = np.zeros((h, w, 4), np.float32)
    for j, r in enumerate(_CUR):
        for i, ch in enumerate(r):
            if ch == 'X': c[j, i] = (0, 0, 0, 255)
            elif ch == 'o': c[j, i] = (255, 255, 255, 255)
    c = cv2.resize(c, (w * k, h * k), interpolation=cv2.INTER_NEAREST)
    paste_rgba(img, c, x + w * k / 2, y + h * k / 2, 1.0, alpha)

# ---------------- rooms seen on a screen ----------------
_room = {}
def room(name, w, h, fx=.5, fy=.5, z=1.0):
    k = (name, w, h, fx, fy, z)
    if k not in _room:
        im = cv2.imread(S + 'rooms/' + name + '.png').astype(np.float32)
        _room[k] = cover(depurple(im), w, h, fx, fy, z)[0]
    return _room[k].copy()

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def path_pts(pts):
    """pts = [(t, x, y), ...] eased between."""
    def f(t):
        if t <= pts[0][0]: return pts[0][1:]
        for (a, b) in zip(pts, pts[1:]):
            if a[0] <= t < b[0]:
                u = ease((t - a[0]) / (b[0] - a[0])); return (lerp(a[1], b[1], u), lerp(a[2], b[2], u))
        return pts[-1][1:]
    return f

def screen_fx(img, t, strength=1.0):
    """light monitor feel: scanlines + vignette (no glitch)."""
    h, w = img.shape[:2]
    img[1::4] *= 1 - .10 * strength
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - .55 * strength * (((xx - w / 2) / (w * .75)) ** 2 + ((yy - h / 2) / (h * .75)) ** 2)
    img *= np.clip(v, 0, 1)[..., None]

def room_view(name, n, t, heads, key, cpath, feet=(.5, .80), sc=3.0, w=W, h=H, fx=.5, fy=.6, z=1.0, cur_k=7, lag=.12, show_cursor=True, hop=0.0, start=None, t0=0):
    """full-frame 'what the monitor shows': room + Codex Pet whose head follows the pixel cursor."""
    img = room(name, w, h, fx, fy, z)
    px, py = feet[0] * w, feet[1] * h
    hx, hy = px, py - 120 * sc
    if key not in heads: heads[key] = Head(n, lambda tt: cpath(tt), t0, lag=lag, start=start)
    rc = heads[key].cell(t, hx, hy)
    if rc == pet.FRONT: rc = idle(t)
    pet.draw(img, n, rc, px, py, sc, hop=hop, tint=pet.scene_tint(img, px, py, sc, .14), glow=0.0, shadow=.6)
    c = cpath(t)
    if show_cursor and c is not None: cursor(img, c[0], c[1], cur_k)
    return img

HEADS = {}

# ---------------- monitor compositing into a locked-off plate ----------------
def into_monitor(frame, content, quad, mask_fn=None):
    """warp content into quad (4 pts TL,TR,BR,BL in frame px); keep plate pixels that are not screen-coloured (occlusion)."""
    h, w = frame.shape[:2]; ch, cw = content.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]), np.float32(quad))
    warp = cv2.warpPerspective(content, M, (w, h), flags=cv2.INTER_AREA)
    m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, np.int32(quad), 255)
    if mask_fn is not None: m = (m > 0) & mask_fn(frame)
    else: m = m > 0
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]
    glow = cv2.GaussianBlur(warp * m, (0, 0), 25) * .25
    return frame * (1 - m) + warp * m + glow * (1 - m)

def screen_mask(lo=120):
    def f(fr):
        b, g, r = fr[..., 0], fr[..., 1], fr[..., 2]
        m = (b > lo) & (g > lo * .85)
        return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)) > 0
    return f

def plate(name, st, z0=1.0, z1=1.0, u=0, fx=.5, fy=.5, raw=False):
    f = frame_at(name, st)
    if f is None:
        f = np.zeros((768, 1344, 3), np.uint8) + np.array((48, 22, 10), np.uint8); cv2.putText(f, name, (40, 80), 0, 2, (120, 120, 120), 3); f = f.astype(np.float32); f[200:500, 600:1200] = (230, 200, 150)
    if raw: return f.copy()
    return cover(f, W, H, fx, fy, lerp(z0, z1, ease(u)))[0]

def lift(img, k=1.5, gm=.8, floor=6):
    """audit v2: the human plates were too dark to read on a phone (mean luma 20-30). lift shadows, keep blacks navy."""
    x = np.clip(img / 255.0, 0, 1) ** gm * k
    return np.minimum(255, x * 255 + np.array([floor * 1.6, floor * .9, floor * .6], np.float32))

def punch(img, z, fx=.5, fy=.5):
    return cover(img, W, H, fx, fy, z)[0]

# ---------------- human silhouette inside a screen (shot 11/12) ----------------
def human_room(t, cpath, w=800, h=800):
    img = room('emptyroom', w, h, .5, .55, 1.0) * .6
    img[..., 0] = np.minimum(255, img[..., 0] * 1.25)
    P = 8; cx, base = w * .5, h * 1.0
    c = cpath(t); tilt = 0 if c is None else float(np.clip((c[0] - cx) / (w * .45), -1, 1))
    m = np.zeros((h // P, w // P), np.uint8)
    def e(x, y, rx, ry): cv2.ellipse(m, (int(x / P), int(y / P)), (int(rx / P), int(ry / P)), 0, 0, 360, 255, -1)
    e(cx, base + 60, 230, 200)                                   # shoulders
    cv2.rectangle(m, (int((cx - 45 + tilt * 20) / P), int((base - 250) / P)), (int((cx + 45 + tilt * 20) / P), int((base - 180) / P)), 255, -1)   # neck
    hx, hy = cx + tilt * 60, base - 300 + abs(tilt) * 12
    e(hx, hy, 92, 105); e(hx - tilt * 16, hy - 46, 100, 74)     # head + hair mass
    for k in (-1, 0, 1): cv2.fillConvexPoly(m, np.int32([[(hx + k * 48 - 24) / P, (hy - 95) / P], [(hx + k * 48 + 28) / P, (hy - 95) / P], [(hx + k * 48 + 16 - tilt * 10) / P, (hy - 150) / P]]), 255)  # messy hair spikes
    rim = cv2.dilate(m, np.ones((3, 3), np.uint8)) & ~m
    M = cv2.resize(m, (w, h), interpolation=cv2.INTER_NEAREST) > 0; R = cv2.resize(rim, (w, h), interpolation=cv2.INTER_NEAREST) > 0
    img[M] = (10, 7, 5); img[R] = (255, 180, 90)
    if c is not None: cursor(img, c[0], c[1], 7)
    return img

# ---------------- the desk mouse (code prop, shot 11/12) ----------------
def mouse_prop(img, x, y, k=7):
    M = ["  XXXXXX  ", " XwwXwwwX ", "XwwwXwwwwX", "XwwwXwwwwX", "XXXXXXXXXX", "XwwwwwwwwX", "XwwwwwwwwX", "XwwwwwwwwX", " XwwwwwwX ", "  XXXXXX  "]
    h, w = len(M), len(M[0]); c = np.zeros((h, w, 4), np.float32)
    for j, r in enumerate(M):
        for i, ch in enumerate(r):
            if ch == 'X': c[j, i] = (20, 16, 14, 255)
            elif ch == 'w': c[j, i] = (215, 205, 195, 255)
    c = cv2.resize(c, (w * k, int(h * k * .62)), interpolation=cv2.INTER_NEAREST)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    s = np.exp(-(((xx - x) / (w * k * .6)) ** 2 + ((yy - y - h * k * .3) / (k * 2.2)) ** 2))[..., None] * .5
    img *= (1 - s)
    paste_rgba(img, c, x, y)

# ---------------- timeline ----------------
T = dict(hand=0.0, shoulder=2.4, quick=4.8, close=7.2, wait=9.6, handup=12.0, ticket=14.4, door=16.8, doorway=19.2, build=21.6,
         desk=24.0, who=26.4, reveal=30.0, end=34.8)
# (t0, t1, text, y, size, colour)
TEXTS = [
    (0.5, 2.35, 'YOU MOVE', .80, 150, WHITE),
    (2.9, 4.75, 'THEY MOVE', .90, 140, YEL),
    (9.6, 10.5, 'WAIT', .50, 300, WHITE),
    (12.2, 14.35, 'WHO MOVED FIRST?', .80, 150, YEL),
    (14.7, 15.6, 'YOU THOUGHT', .22, 120, WHITE),
    (15.6, 16.75, 'YOU GOT A TICKET', .22, 140, WHITE),
    (17.0, 17.9, 'YOU THOUGHT', .22, 120, WHITE),
    (17.9, 19.15, 'YOU FOUND THE DOOR', .22, 140, WHITE),
    (19.4, 20.3, 'YOU THOUGHT', .20, 120, WHITE),
    (20.3, 21.55, 'YOU PICKED A CAT', .20, 140, WHITE),
    (22.8, 23.95, 'THEY PICKED YOU', .50, 200, YEL),
    (24.5, 26.3, 'NOW LOOK AGAIN', .90, 110, WHITE),
    (26.4, 29.95, 'WHO OWNS WHO?', .935, 130, YEL),
    (30.4, 32.3, 'THE REVEAL IS WAITING', .20, 130, WHITE),
    (32.4, 34.7, 'THE CATS ARE STILL CHOOSING', .20, 116, YEL),
]
HITS = [2.4, 9.6, 12.0, 14.4, 16.8, 19.2, 21.6, 22.8, 26.4, 30.0, 34.8]
g = lambda k, d: G.get(k, d)

def sh_hand(t):
    u = t / 2.4; return lift(plate(g('hand_take', 'hand'), g('hand_off', 1.0) + t * .9, 1.0, 1.10, u), 1.7, .72)

def sh_shoulder(t):
    a = T['shoulder']; u = (t - a) / 2.4
    fr = plate(g('shoulder_take', 'shoulder'), g('shoulder_off', .5) + (t - a), raw=True)
    cp = path_pts([(a, 1050, 250), (a + .5, 1050, 250), (a + 1.7, 250, 380), (a + 2.4, 220, 420)])
    c = room_view('clean_neon', 10, t, HEADS, 'sh', cp, feet=(.5, .93), sc=3.3, w=1280, h=720, fy=.62, cur_k=6, t0=a)
    q = g('shoulder_quad', [[520, 150], [1250, 150], [1250, 560], [520, 560]])
    fr = into_monitor(fr, c, q, screen_mask(g('shoulder_lo', 120)))
    return cover(fr, W, H, g('shoulder_fx', .6), .5, lerp(1.0, 1.12, ease(u)))[0]

QUICK = [('clean_gamer', 2, [(0, 500, 700), (.55, 1500, 420)]), ('clean_jungle', 6, [(0, 1300, 800), (.55, 1250, 140)]),
         ('clean_gold', 5, [(0, 1400, 300), (.55, 420, 320)]), ('clean_library', 1, None)]
def sh_quick(t):
    a = T['quick']; i = min(3, int((t - a) / .6)); b = a + i * .6; name, n, pts = QUICK[i]
    if pts is None: cp = lambda tt: (960 + 520 * math.cos((tt - b) * 11), 480 + 300 * math.sin((tt - b) * 11))
    else: cp = path_pts([(b + p[0], p[1], p[2]) for p in pts])
    img = room_view(name, n, t, HEADS, 'q%d' % i, cp, feet=(.5, .88), sc=3.6, fy=.62, z=1.15, lag=.05, t0=b - .25, start=[10, 6, 4, 8][i])
    screen_fx(img, t, .7); return punch(img, 1 + .05 * (t - b) / .6)

def sh_close(t):
    a = T['close']
    def cp(tt):
        if tt > a + 1.0: return (1500, 620)                      # the cursor stops...
        return path_pts([(a, 300, 560), (a + 1.0, 1500, 620)])(tt)
    def hp(tt):                                                  # ...the head does not: it keeps turning, to the viewer
        if tt > a + 1.45: return None
        return cp(tt)
    img = room('clean_neon', W, H, .5, .62, 1.5)
    px, py, sc = W * .5, H * 1.02, 5.2
    if 'cl' not in HEADS: HEADS['cl'] = Head(10, hp, a - .3, lag=.08, step=1 / 9, start=11)
    rc = HEADS['cl'].cell(t, px, py - 120 * sc)
    if rc == pet.FRONT: rc = (0, 0)
    pet.draw(img, 10, rc, px, py, sc, tint=pet.scene_tint(img, px, py, sc, .12), glow=0.0, shadow=.5)
    c = cp(t); cursor(img, c[0], c[1], 8)
    screen_fx(img, t, .7)
    k = max(0, (t - (a + 1.5)) / .9)
    img = punch(img, 1 + .02 * (t - a) + .16 * ease(k), .5, .40)
    return img * (1 - .25 * ease(k))

def sh_wait(t):
    a = T['wait']
    if t < a + .9: return np.zeros((H, W, 3), np.float32) + CHAR
    b = a + .9; u = (t - b) / 1.5                                # slow-motion replay, split screen: cat first, hand after
    img = np.zeros((H, W, 3), np.float32)
    def cp(tt): return path_pts([(b + .75, 1500, 420), (b + 1.4, 300, 470)])(tt)
    def hp(tt): return (300, 470) if tt > b + .2 else (1500, 420)   # the head leaves BEFORE the cursor does
    L = room('clean_neon', W, H, .5, .62, 1.5)
    px, py, sc = W * .5, H * 1.02, 5.2
    if 'wt' not in HEADS: HEADS['wt'] = Head(10, hp, b - .6, lag=0, step=1 / 6, start=4)
    rc = HEADS['wt'].cell(t, px, py - 120 * sc)
    pet.draw(L, 10, rc, px, py, sc, glow=0.0, shadow=.5)
    c = cp(t); cursor(L, c[0], c[1], 8); screen_fx(L, t, .7)
    R = plate(g('hand_take', 'hand'), g('hand_off', 1.0) + max(0, (t - b - .55)) * .45 + .2, 1.25, 1.3, u)
    img[:, :W // 2] = L[:, W // 4:W // 4 + W // 2]; img[:, W // 2:] = lift(R[:, W // 4:W // 4 + W // 2], 1.9, .7)
    img[:, W // 2 - 4:W // 2 + 4] = 255
    for (x, top, lab, t1, col) in ((W * .25, 'THE CAT', 'FIRST', b + .2, YEL), (W * .75, 'YOU', 'SECOND', b + .75, WHITE)):
        paste_rgba(img, text_layer(top, 90, WHITE), x, H * .10)
        if t >= t1: paste_rgba(img, text_layer(lab, 170, col), x, H * .86, 1 + .6 * max(0, 1 - (t - t1) / .1) ** 2)
    return img

def sh_handup(t):
    a = T['handup']; u = (t - a) / 2.4
    if t < a + 1.3: return lift(plate(g('handup_take', 'handup'), g('handup_off', 1.6) + (t - a), 1.0, 1.08, u), 1.5, .78)
    b = a + 1.3                                                  # nobody holds the mouse: the cursor goes where the cat looks
    cp = path_pts([(b, 1400, 300), (b + .9, 480, 760)])
    hp = lambda tt: (300, 900)
    img = room('clean_neon', W, H, .5, .62, 1.15)
    px, py, sc = W * .5, H * .9, 3.6
    if 'hu' not in HEADS: HEADS['hu'] = Head(10, hp, b - 1, lag=0, start=5)
    pet.draw(img, 10, HEADS['hu'].cell(t, px, py - 120 * sc), px, py, sc, glow=0.0, shadow=.6)
    c = cp(t); cursor(img, c[0], c[1], 7); screen_fx(img, t, .7)
    return punch(img, 1 + .04 * (t - b))

def button(img, cx, cy, txt, pressed=False):
    lay = text_layer(txt, 64, (20, 16, 14)); h, w = lay.shape[:2]; o = 8 if pressed else 0
    x0, y0, x1, y1 = int(cx - w / 2 - 20), int(cy - h / 2 + o), int(cx + w / 2 + 20), int(cy + h / 2 + o)
    img[y0 + 12:y1 + 12 - o, x0 + 12 - o:x1 + 12 - o] *= .2
    img[y0:y1, x0:x1] = (0, 212, 255); cv2.rectangle(img, (x0, y0), (x1, y1), (0, 0, 0), 6)
    f = text_layer(txt, 64, (20, 16, 14)); a = (f[..., :3].sum(2) < 1)  # crude: draw dark text
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(FONT, 64)
    bb = fo.getbbox(txt); d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1] + o), txt, font=fo, fill=(14, 16, 20))
    img[:] = np.array(im).astype(np.float32)

def sh_ticket(t):
    a = T['ticket']; u = (t - a) / 2.4
    if t < a + 1.0:                                              # the cat is already looking at the button when the cursor gets there
        bx, by = 1420, 470
        cp = path_pts([(a, 300, 900), (a + .7, bx - 20, by)])
        img = room('clean_neon', W, H, .5, .62, 1.15)
        px, py, sc = W * .40, H * .9, 3.6
        if 'tk' not in HEADS: HEADS['tk'] = Head(10, lambda tt: (bx, by), a - 1, lag=0, start=3)
        pet.draw(img, 10, HEADS['tk'].cell(t, px, py - 120 * sc), px, py, sc, glow=0.0, shadow=.6)
        button(img, bx, by, 'PRINT MY TICKET', pressed=t > a + .78)
        c = cp(t); cursor(img, c[0], c[1], 7); screen_fx(img, t, .7)
        return punch(img, 1 + .05 * (t - a))
    return plate(g('printer_take', 'printer'), g('printer_off', 1.0) + (t - a - 1.0) * 2.4, 1.0, 1.08, u)

def sh_door(t):
    a = T['door']; u = (t - a) / 2.4
    return plate(g('door_take', 'door'), g('door_off', 1.5) + (t - a) * 2.2, 1.0, 1.10, u, g('door_fx', .5), g('door_fy', .5))

def sh_doorway(t):
    a = T['doorway']; u = (t - a) / 2.4
    fr = plate(g('doorway_take', 'doorway'), g('doorway_off', 1.0) + (t - a), raw=True)
    fh, fw = fr.shape[:2]; k = 1.0
    px, py = g('doorway_feet', [520, 640]); px *= k; py *= k; sc = g('doorway_sc', 1.5) * k
    tx, ty = g('doorway_target', [900, 250]); tx *= k; ty *= k
    if 'dw' not in HEADS: HEADS['dw'] = Head(10, lambda tt: (tx, ty), a - 2, lag=0, start=4)
    rc = HEADS['dw'].cell(t, px, py - 120 * sc)
    pet.draw(fr, 10, rc, px, py, sc, tint=pet.scene_tint(fr, px, py, sc, .2), glow=0.0, shadow=.7)
    if t < a + 1.1: return cover(fr, W, H, .5, .5, 1.0 + .03 * (t - a))[0]
    return cover(fr, W, H, px / fw, (py - 90 * sc) / fh, 1.9 + .12 * (t - a - 1.1))[0]      # snap in on the cat who was waiting

MONT = [('b', 0.0, .7), ('c', 6, 'clean_jungle', .25), ('c', 5, 'clean_gold', .25), ('b', 2.6, 99)]
def sh_build(t):
    a = T['build']; x = a
    for i, m in enumerate(MONT):
        d = m[-1]
        if t < x + d or i == len(MONT) - 1:
            if m[0] == 'b':
                last = i == len(MONT) - 1          # audit v2: open close on the windows so the people read, lifted; wide only for the slam
                return lift(plate(g('building_take', 'building'), g('building_off', .3) + m[1] + (t - x), 1.0 if last else 1.9, 1.08 if last else 1.6, (t - x) / max(.3, min(d, 1.2)), .42, .45), 1.25, .85, 0)
            n, name = m[1], m[2]
            cp = lambda tt: (300, 300)
            img = room_view(name, n, t, HEADS, 'm%d' % i, cp, feet=(.5, .9), sc=4.0, fy=.62, z=1.2, lag=0, show_cursor=False, t0=x - .05, start=5)
            screen_fx(img, t, .7); return img
        x += d

YAW = [(0, 0), (14, 0), (28, -.6), (42, -1), (56, -1), (66, -.3), (74, 0), (84, .4), (98, .9), (108, 1), (118, .7), (128, 0), (140, 0)]   # humanbox_a head turn, keyed by eye from the take
def yaw(ct):
    f = ct * 24
    for (p, q) in zip(YAW, YAW[1:]):
        if p[0] <= f <= q[0]: return lerp(p[1], q[1], (f - p[0]) / (q[0] - p[0]))
    return 0.0
def human_clip_t(t):
    a, w0 = T['desk'], T['who']
    return (t - a) * .375 if t < w0 else .9 + (t - w0) * 1.39
def human_view(t):
    """audit v2: the human inside the monitor is real H3 footage (hoodie, lit, face in shadow) whose head follows the cursor the cat moves."""
    ct = human_clip_t(t)
    f = frame_at('humanbox', ct)
    img = lift(f[150:1000, 520:1340].copy(), 1.25, .9, 0)
    cx = 410 + yaw(ct + .32) * 290; cy = 200 - abs(yaw(ct + .32)) * 20      # the cursor leads, the head follows
    cursor(img, cx, cy, 9)
    return img, yaw(ct + .32)

def desk_scene(t, a):
    fr = plate(g('desk_take', 'desk'), g('desk_off', 1.0) + (t - a) * .5, raw=True)
    fh, fw = fr.shape[:2]; k = 1.0
    q = [[p[0] * k, p[1] * k] for p in g('desk_quad', [[760, 180], [1240, 200], [1240, 480], [760, 470]])]
    c, yw = human_view(t)
    fr = into_monitor(fr, c, q, screen_mask(g('desk_lo', 120)))
    px, py = g('desk_feet', [520, 560]); sc = g('desk_sc', 1.5)
    cx0 = (q[0][0] + q[1][0]) / 2 + yw * 200; cy0 = (q[0][1] + q[3][1]) / 2 - 80
    mx, my = px + g('desk_mouse_dx', 150) + yw * 60, py - 6            # the mouse under the paw slides with the cursor
    if 'dk' not in HEADS: HEADS['dk'] = Head(10, lambda tt: (cx0, cy0), a - 2, lag=0, start=4)
    rc = pet.LOOK[4] if yw > .35 else (pet.LOOK[3] if yw > -.35 else pet.LOOK[2])   # the cat watches its cursor
    mouse_prop(fr, mx, my, 11)
    pet.draw(fr, 10, rc, px, py, sc, tint=pet.scene_tint(fr, px, py, sc, .2), glow=0.0, shadow=.75)
    return fr, (px / fw, (py - 60 * sc) / fh)

def sh_desk(t):
    a = T['desk']; fr, _ = desk_scene(t, a)
    return cover(fr, W, H, .5, .5, 1.0 + .04 * ease((t - a) / 2.4))[0]

def sh_who(t):
    a = T['who']; fr, f = desk_scene(t, T['desk'])
    u = (t - a) / 3.6
    return cover(fr, W, H, g('who_fx', .62), g('who_fy', .45), 1.2 + .1 * u)[0]

def sh_reveal(t):
    a = T['reveal']; u = (t - a) / 4.8
    img = plate(g('reveal_take', 'reveal'), g('reveal_off', .4) + (t - a) * .95, 1.0, 1.10, u)
    px, py, sc = 300, 1085, 2.7                                  # Beanie in the foreground, watching the covered frame
    if 'rv' not in HEADS: HEADS['rv'] = Head(10, lambda tt: (None if tt < a + .9 else (1100, 500)), a - 1, lag=0, step=1 / 8, start=8)
    rc = HEADS['rv'].cell(t, px, py - 120 * sc)
    if rc == pet.FRONT: rc = idle(t)
    pet.draw(img, 10, rc, px, py, sc, tint=pet.scene_tint(img, px, py, sc, .25), glow=0.0, shadow=.6)
    return img

END = [(1, -.36), (6, -.18), (10, 0.0), (5, .18), (2, .36)]
def sh_end(t):
    a = T['end']; u = t - a
    img = np.zeros((H, W, 3), np.float32) + CHAR
    L = logo_w(W * .42); paste_rgba(img, L, W / 2, H * .17, 1 + .4 * max(0, 1 - u / .12) ** 2)
    cp0 = path_pts([(a + .6, -80, 560), (a + 2.0, W + 80, 500)])
    def cp(tt): return cp0(tt) if a + .5 <= tt <= a + 2.0 else None     # crosses, leaves, and then they all look at you
    for j, (n, dx) in enumerate(END):
        px, py, sc = W * (.5 + dx), H * .72, 2.3
        kk = 'e%d' % j
        if kk not in HEADS: HEADS[kk] = Head(n, cp, a, lag=.04 * j, start=8)
        rc = HEADS[kk].cell(t, px, py - 120 * sc)
        hop = 0
        if rc == pet.FRONT: rc = idle(t, j * .3)
        if u > 2.5 + j * .08:
            v = u - 2.5 - j * .08
            if v < .45: rc = pet.HOP[min(4, int(v / .09))]; hop = 60 * math.sin(math.pi * v / .45)
        pet.draw(img, n, rc, px, py, sc, hop=hop, glow=0.0, shadow=.5)
    c = cp(t)
    if c is not None: cursor(img, c[0], c[1], 7)
    if u > 2.5: paste_rgba(img, text_layer('GET CHOSEN', 150, YEL), W / 2, H * .86, 1 + .6 * max(0, 1 - (u - 2.5) / .12) ** 2)
    if u > 3.1: paste_rgba(img, text_layer('WEIRDCATS.XYZ', 56, (235, 235, 235)), W / 2, H * .95, 1.0, min(1, (u - 3.1) / .3))
    if t > DUR - 1.3: img *= max(0, (DUR - .15 - t) / 1.15) ** 1.3
    return img

ORDER = ['hand', 'shoulder', 'quick', 'close', 'wait', 'handup', 'ticket', 'door', 'doorway', 'build', 'desk', 'who', 'reveal', 'end']
FN = dict(hand=sh_hand, shoulder=sh_shoulder, quick=sh_quick, close=sh_close, wait=sh_wait, handup=sh_handup, ticket=sh_ticket, door=sh_door,
          doorway=sh_doorway, build=sh_build, desk=sh_desk, who=sh_who, reveal=sh_reveal, end=sh_end)
def shot_name(t):
    cur = ORDER[0]
    for k in ORDER:
        if t >= T[k]: cur = k
    return cur

def render(t):
    k = shot_name(t); img = FN[k](t).astype(np.float32)
    if t < .35: img *= t / .35
    if k == 'desk' and t < T['desk'] + .08: img *= 0                    # hard cut to black, then the reversal
    if k == 'reveal' and t > T['end'] - .25: img *= max(0, (T['end'] - t) / .25)
    for (a, b, txt, y, size, col) in TEXTS: slam(img, t, a, b, txt, y, size, col)
    for h0 in HITS:
        kk = .5 if h0 in (9.6, 26.4) else .2
        if 0 <= t - h0 < .1: img += (255 - img) * kk * (1 - (t - h0) / .1)
    if 9.6 <= t < 9.85 or 26.4 <= t < 26.65:                            # impact shake
        r = np.random.default_rng(int(t * 1000)); s = (r.random(2) - .5) * 30 * (1 - ((t - (9.6 if t < 20 else 26.4)) / .25))
        img = np.roll(img, (int(s[0]), int(s[1])), axis=(0, 1))
    if k not in ('end', 'wait') or (k == 'wait' and t >= T['wait'] + .9):
        if t >= 2.4:
            L = logo_w(W * .13); m = int(W * .022); paste_rgba(img, L, m + L.shape[1] / 2, m + L.shape[0] / 2, 1.0, .85)
    return img

if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = []; dv = 3
        for t in ts:
            HEADS.clear(); im = np.clip(render(t), 0, 255).astype(np.uint8); im = cv2.resize(im, (W // dv, H // dv), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{t:.2f}", (6, H // dv - 10), 0, .7, (0, 255, 255), 2); tiles.append(im)
        cols = 4
        while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [1, 85]); sys.exit()
    out = sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else int(DUR * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
