# film.py : "THE PAGE" OpenSea overview video (04/12/2026). 120 BPM, bar = 2 s, music drop at 2.0 s.
# python3 film.py h|v preview t,t,.. out.jpg   |   python3 film.py h|v render out.mp4 [a b]
import os, sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FPS = 30; DUR = 34.5
FONT = S + 'src/PixelifyWC6-Bold.ttf'
YEL = (0, 212, 255)
GRN = (100, 224, 0); BLU = (255, 125, 47)
BG = (15, 13, 12)

# ---------------- sources ----------------
_vid = {}
def vframe(name, st, loop=True):
    if name not in _vid:
        cap = cv2.VideoCapture(S + 'src/' + name); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _vid[name] = (fr, cap.get(cv2.CAP_PROP_FPS) or 30)
    fr, fps = _vid[name]; i = int(st * fps)
    i = i % len(fr) if loop else min(i, len(fr) - 1)
    return fr[i].astype(np.float32)

_img = {}
def still(name):
    if name not in _img:
        if name.endswith('.gif'):
            im = Image.open(S + 'src/' + name); fr = []
            for i in range(im.n_frames):
                im.seek(i); fr.append((cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR).astype(np.float32), im.info.get('duration', 100) / 1000))
            _img[name] = fr
        else:
            _img[name] = [(cv2.imread(S + 'src/' + name).astype(np.float32), 1)]
    return _img[name]

def src_frame(name, st):
    if name.endswith('.mp4'): return vframe(name, st)
    fr = still(name)
    if len(fr) == 1: return fr[0][0]
    tot = sum(d for _, d in fr); u = st % tot
    for f, d in fr:
        if u < d: return f
        u -= d
    return fr[-1][0]

def depurple(f):
    hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 125) & (hsv[..., 0] <= 165) & (hsv[..., 1] > 40)
    hsv[..., 0][m] = 110
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).astype(np.float32)

def cover(f, W, H, fx=.5, fy=.5, z=1.0, interp=cv2.INTER_LINEAR):
    h, w = f.shape[:2]; s = max(W / w, H / h) * z; nw, nh = math.ceil(w * s), math.ceil(h * s)
    r = cv2.resize(f, (nw, nh), interpolation=interp)
    x0 = int(np.clip(fx * nw - W / 2, 0, nw - W)); y0 = int(np.clip(fy * nh - H / 2, 0, nh - H))
    return r[y0:y0 + H, x0:x0 + W].copy()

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
        halo = cv2.GaussianBlur(O, (0, 0), size * .18) * .6
        a = np.maximum(np.maximum(O, halo), M)
        rgb = np.array(col, np.float32) * M[..., None]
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
    if lay.shape[1] > W * .94: lay = cv2.resize(lay, (int(W * .94), int(lay.shape[0] * W * .94 / lay.shape[1])), interpolation=cv2.INTER_AREA)
    sc = 1.0 + 0.7 * max(0, 1 - u / .1) ** 2
    sh = (0.5 - np.random.default_rng(int(t * 1000)).random(2)) * 22 * max(0, 1 - u / .22)
    a = min(1, u / .04) * min(1, (t1 - t) / fade)
    paste_rgba(img, lay, W / 2 + sh[0], cy * H + sh[1], sc, a)

# ---------------- shots ----------------
# (t0, t1, src, src_t0, speed, z0, z1, fx0, fx1, fy, vertical-mode)
# vertical-mode 'cover' = fill the 9:16 frame (pan), 'fit' = full-width card over a blurred copy
SHOTS = [
 (0.0, 2.0, '01-it-watches-back-1920x1080.mp4', 0.0, 1.0, 1.55, 1.62, .45, .5, .42, ('cover', 1.5, .38)),
 (2.0, 4.0, '01-it-watches-back-1920x1080.mp4', 2.0, 1.0, 1.5, 1.55, .53, .53, .2, ('cover', 1.45, .36)),
 (4.0, 6.0, '08-born-on-giphy-1920x1080.mp4', 0.0, 1.0, 1.12, 1.18, .5, .5, .42, 'fit'),
 (6.0, 8.0, '08-born-on-giphy-1920x1080.mp4', 2.0, 1.0, 1.9, 2.0, .3, .38, .35, 'cover'),
 (8.0, 10.0, '02-same-cats-different-reality-1600x900.jpg', 0, 1, 1.28, 1.34, .5, .5, .6, 'fit'),
 (10.0, 12.0, '02-same-cats-different-reality-1600x900.jpg', 0, 1, 2.6, 2.75, .81, .81, .58, 'cover'),
 (12.0, 14.0, '03-what-we-built-1600x900.jpg', 0, 1, 1.9, 1.95, .2, .32, .44, 'fit'),
 (14.0, 16.0, '03-what-we-built-1600x900.jpg', 0, 1, 1.25, 1.3, .5, .5, .62, 'fit'),
 (16.0, 18.0, 'banner-desktop-8x3.mp4', 0.0, 1.0, 1.0, 1.08, .5, .5, .5, 'cover'),
 (18.0, 20.0, 'banner-desktop-8x3.mp4', 2.0, 1.0, 1.5, 1.6, .5, .5, .45, 'cover'),
 (20.0, 24.0, 'doors'),
 (24.0, 26.0, '05-after-the-mint-rooms-1600x900.jpg', 0, 1, 1.45, 1.55, .38, .4, .6, ('cover', 1.5, .55)),
 (26.0, 28.0, '05-after-the-mint-rooms-1600x900.jpg', 0, 1, 1.28, 1.32, .5, .5, .6, 'fit'),
 (28.0, 30.0, '06-roadmap-1600x900.gif', 0, 1, 1.8, 1.85, .82, .82, .66, 'cover'),
 (30.0, 32.0, '07-find-the-cats-1600x900.jpg', 0, 1, 1.3, 1.34, .5, .5, .6, 'fit'),
 (32.0, DUR, 'end'),
]
# (t0, t1, text, y_h, y_v, size_h, size_v, colour)
TEXTS = [
 (0.45, 1.95, 'OPEN IT.', .82, .9, 96, 84, None),
 (2.0, 3.95, 'IT WATCHES BACK.', .9, .9, 124, 92, None),
 (4.0, 5.95, 'BORN ON GIPHY.', .14, .2, 124, 92, None),
 (6.0, 7.95, '30M+ VIEWS.', .5, .5, 190, 150, YEL),
 (8.0, 9.95, 'SAME CATS.', .14, .2, 124, 100, None),
 (10.0, 11.95, 'DIFFERENT REALITY.', .86, .14, 116, 82, None),
 (12.0, 13.95, 'BUILT', .5, .5, 190, 150, None),
 (12.5, 13.95, 'BEFORE THE MINT.', .66, .6, 110, 80, YEL),
 (14.0, 15.95, 'PETS. PLUSH. GAMES. MAPS.', .5, .5, 100, 62, None),
 (16.0, 17.95, 'THE CROSSING.', .84, .8, 130, 96, None),
 (18.0, 19.95, 'TWO DAYS. FOUR DOORS.', .84, .8, 110, 76, None),
 (20.0, 23.95, 'DAY TWO. TODAY.', .14, .16, 110, 84, None),
 (24.0, 25.95, 'HOLD A CAT.', .86, .8, 124, 96, None),
 (26.0, 27.95, 'GET A ROOM.', .14, .2, 124, 100, YEL),
 (28.0, 28.45, 'ARCADE.', .5, .5, 150, 120, None),
 (28.5, 28.95, 'PFP TOOLS.', .5, .5, 150, 110, None),
 (29.0, 29.45, 'GIF MAKER.', .5, .5, 150, 110, None),
 (29.5, 29.95, 'PET ITEMS.', .5, .5, 150, 110, None),
 (30.0, 31.95, 'OFFICIAL LINKS ONLY.', .45, .45, 120, 80, None),
 (30.6, 31.95, 'WEIRDCATS.XYZ', .6, .55, 90, 70, YEL),
]
HITS = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 28.5, 29.0, 29.5, 30.0, 32.0]

def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]

def plate(s, t, W, H, V):
    t0, t1, src, st0, sp, z0, z1, fx0, fx1, fy, vm = s
    u = (t - t0) / (t1 - t0); st = st0 + (t - t0) * sp
    z = z0 + (z1 - z0) * u; fx = fx0 + (fx1 - fx0) * u
    z *= 1 + .05 * max(0, 1 - (t - t0) / .25) ** 2                       # punch-in on every cut
    for h0 in HITS:
        if 0 <= t - h0 < .12 and h0 != t0: z *= 1 + .03 * (1 - (t - h0) / .12)
    f = depurple(src_frame(src, st))
    if V and isinstance(vm, tuple): z = vm[1] * (z / z0); fy = vm[2]; vm = 'cover'
    elif V and vm == 'cover': z = z * .62
    if not V or vm == 'cover':
        if False: pass                                                  # 9:16 crop of a 16:9 plate is already ~3x
        img = cover(f, W, H, fx, fy, max(1.0, z))
    else:
        bg = cover(f, W, H, .5, .5, 1.0); img = cv2.GaussianBlur(bg, (0, 0), 30) * .16
        cw = W * .96 * (1 + (z - z0) * .5); ch = cw * f.shape[0] / f.shape[1]
        card = cv2.resize(f, (int(cw), int(ch)), interpolation=cv2.INTER_AREA)
        lay = np.dstack([card, np.full(card.shape[:2], 255, np.float32)])
        paste_rgba(img, lay, W / 2, H * .5)
    for a, b in DIM:
        if a <= t0 < b: img = img * .42
    return img.astype(np.float32)

DIM = [(6.0, 8.0), (12.0, 16.0), (28.0, 32.0)]

# ---------------- doors (day two) ----------------
RB = [(58, 69, 255), (10, 159, 255), (0, 233, 255), (0, 255, 100), (219, 234, 0), (255, 125, 47)]
def door_card(img, cx, cy, w, h, phase, when, ink, pets, t, u):
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    cv2.rectangle(img, (x0, y0), (x0 + int(w), y0 + int(h)), (24, 20, 17), -1)
    b = max(6, int(w / 60))
    for k in range(0, int(w), b):
        cv2.rectangle(img, (x0 + k, y0), (x0 + k + b, y0 + b), RB[(k // b) % 6], -1)
        cv2.rectangle(img, (x0 + k, y0 + int(h) - b), (x0 + k + b, y0 + int(h)), RB[5 - (k // b) % 6], -1)
    for k in range(0, int(h), b):
        cv2.rectangle(img, (x0, y0 + k), (x0 + b, y0 + k + b), RB[(k // b) % 6], -1)
        cv2.rectangle(img, (x0 + int(w) - b, y0 + k), (x0 + int(w), y0 + k + b), RB[5 - (k // b) % 6], -1)
    paste_rgba(img, text_layer(phase, int(w * .16)), cx, y0 + h * .2)
    paste_rgba(img, text_layer(when, int(w * .075), ink), cx, y0 + h * .37)
    sc = w / 560
    for j, n in enumerate(pets):                                           # cats grounded on the card floor, heads following the cursor
        X = cx + (j - (len(pets) - 1) / 2) * w * .3
        ph = j * .41 + len(phase) * .1
        rc = pet.look_cell(_look(n), t + ph)
        if rc == pet.FRONT: rc = pet.IDLE[int((t + ph) / .16) % len(pet.IDLE)]
        hop = 0.0
        if 0 <= u - .35 - j * .1 < .6:
            v = u - .35 - j * .1; rc = pet.HOP[int(v / .12) % 5]; hop = abs(math.sin(v / .6 * math.pi)) * 22 * sc
        pet.draw(img, n, rc, X, y0 + h * .9, sc, hop=hop, glow=0.0, shadow=.7)

_lk = {}
def _look(n):
    if n not in _lk: _lk[n] = pet.look_script(n * 11 + 5, 40, rate=.9)
    return _lk[n]

def doors(img, t, W, H, V):
    u = t - 20.0
    bg = depurple(vframe('banner-desktop-8x3.mp4', 4.0 + u * .4))
    img[:] = cv2.GaussianBlur(cover(bg, W, H, .5, .5, 1.3), (0, 0), 10) * .25
    cards = [('FCFS', '14:00-17:00 UTC', GRN, [10, 7]), ('PUBLIC', 'FROM 17:00 UTC', BLU, [1, 24])]
    for i, (ph, wh, ink, ps) in enumerate(cards):
        v = u - .5 - i * .5
        if v < 0: continue
        if V: w, h = W * .78, H * .3; cx, cy = W / 2, H * (.42 + i * .33)
        else: w, h = W * .36, H * .62; cx, cy = W * (.3 + i * .4), H * .58
        k = 1 + .25 * max(0, 1 - v / .12) ** 2
        sh = (0.5 - np.random.default_rng(int(t * 1000) + i).random(2)) * 20 * max(0, 1 - v / .2)
        door_card(img, cx + sh[0], cy + sh[1], w * k, h * k, ph, wh, ink, ps, t, v)
    if u > 2.0:                                                            # "your ticket picks the door"
        v = u - 2.0
        paste_rgba(img, text_layer('YOUR TICKET PICKS THE DOOR.', 64 if not V else 50, YEL), W / 2, H * (.95 if not V else .93), 1 + .4 * max(0, 1 - v / .1) ** 2)

# ---------------- end card ----------------
END_PETS = [10, 7, 2, 1, 20, 24]
def end_card(img, t, W, H, V):
    u = t - 32.0
    img[:] = BG
    img += (255 - img) * max(0, 1 - u / .3) ** 2
    L = logo_w(W * (.5 if not V else .8)); paste_rgba(img, L, W / 2, H * (.27 if not V else .3), 1 + .4 * max(0, 1 - u / .12) ** 2)
    if u > .5: paste_rgba(img, text_layer('FCFS TODAY. 14:00 UTC.', 84 if not V else 76, YEL), W / 2, H * (.47 if not V else .45), 1 + .45 * max(0, 1 - (u - .5) / .12) ** 2)
    if u > 1.0: paste_rgba(img, text_layer('ONLY ON OPENSEA.', 64 if not V else 60), W / 2, H * (.58 if not V else .52), 1 + .35 * max(0, 1 - (u - 1.0) / .12) ** 2)
    sc = (1.05 if not V else 1.05); gap = W * (.13 if not V else .16); y = H * (.92 if not V else .72)
    for j, n in enumerate(END_PETS):
        X = W / 2 + (j - 2.5) * gap; ph = j * .37
        rc = pet.look_cell(_look(n), t + ph)
        if rc == pet.FRONT: rc = pet.IDLE[int((t + ph) / .16) % len(pet.IDLE)]
        hop = 0.0; v = u - .2 - j * .07
        if 0 <= v < .6: rc = pet.HOP[int(v / .12) % 5]; hop = abs(math.sin(v / .6 * math.pi)) * 30 * sc
        pet.draw(img, n, rc, X, y, sc, hop=hop, glow=0.0, shadow=.7)
    if t > 33.2: img *= max(0, (DUR - t) / (DUR - 33.2)) ** 1.3

def cursor(img, t, W, H, V):          # pixel cursor sweeping on the intro (the art follows it)
    if t >= 2.0: return
    x = W * (.25 + .5 * (.5 - .5 * math.cos(t / 2.0 * math.pi))); y = H * (.3 + .06 * math.sin(t * 3))
    pts = np.array([[0, 0], [0, 17], [4, 13], [7, 20], [10, 19], [7, 12], [12, 12]], np.float32) * (3.2 if not V else 3.6)
    cv2.fillPoly(img, [(pts + [x, y]).astype(np.int32)], (255, 255, 255)); cv2.polylines(img, [(pts + [x, y]).astype(np.int32)], True, (0, 0, 0), 3)

def render(t, V):
    W, H = (1080, 1920) if V else (1920, 1080)
    s = shot_at(t); img = np.zeros((H, W, 3), np.float32)
    if s[2] == 'doors': doors(img, t, W, H, V)
    elif s[2] == 'end': end_card(img, t, W, H, V)
    else: img = plate(s, t, W, H, V)
    if t < 2.0: img *= .55 + .45 * min(1, t / 1.6)                         # pre-drop: dim, cursor wakes it up
    if t < .3: img *= t / .3
    for (a, b, txt, yh, yv, sh_, sv, col) in TEXTS:
        slam(img, t, a, b, txt, yv if V else yh, sv if V else sh_, col or (255, 255, 255))
    for h0, k in ((2.0, .6), (12.0, .3), (20.0, .3), (28.0, .3)):
        if 0 <= t - h0 < .12: img += (255 - img) * k * (1 - (t - h0) / .12)
    if s[2] not in ('end',) and t >= 2.0:                                  # watermark: new logo top-left
        L = logo_w(W * (.13 if not V else .24)); m = int(W * .022)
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
