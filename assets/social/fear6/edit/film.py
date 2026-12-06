# film.py : "FEAR: 6" crypto-now film (06/12/2026). 120 BPM, bar = 2 s.
# python3 film.py h|v preview t,t,.. out.jpg   |   python3 film.py h|v render out.mp4 [a b]
import os, sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
S = '/home/user/fear6/'
FPS = 30; DUR = 37.0
FONT = S + 'src/PixelifyWC6-Bold.ttf'
RED = (60, 50, 255); YEL = (0, 212, 255); WHITE = (255, 255, 255)

_vid = {}
def frame_at(name, st):
    p = S + 'h3/pick/' + name + '.mp4'
    if not os.path.exists(p): return None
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
    v['cache'][i] = depurple(f.astype(np.float32))
    return v['cache'][i]

def depurple(f):
    hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 125) & (hsv[..., 0] <= 168) & (hsv[..., 1] > 45)
    hsv[..., 0][m] = 112
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).astype(np.float32)

def cover(f, W, H, fx=.5, fy=.5, z=1.0):
    h, w = f.shape[:2]; s = max(W / w, H / h) * z; nw, nh = math.ceil(w * s), math.ceil(h * s)
    r = cv2.resize(f, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = int(np.clip(fx * nw - W / 2, 0, nw - W)); y0 = int(np.clip(fy * nh - H / 2, 0, nh - H))
    return r[y0:y0 + H, x0:x0 + W].copy(), (s, x0, y0)

_tl = {}
def text_layer(txt, size, col=WHITE):
    k = (txt, size, col)
    if k not in _tl:
        f = ImageFont.truetype(FONT, size); bb = f.getbbox(txt); pad = int(size * .45)
        w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
        ow = max(3, size // 16)
        m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); d.text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
        M = np.array(m).astype(np.float32) / 255
        O = cv2.dilate((M > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1))).astype(np.float32)
        halo = cv2.GaussianBlur(O, (0, 0), size * .16) * .55
        a = np.maximum(np.maximum(O, halo), M)
        rgb = np.zeros((h, w, 3), np.float32) + np.array(col, np.float32) * M[..., None]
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

def slam(img, t, t0, t1, txt, cy, size, col=WHITE, fade=.07, shake=22):
    if not (t0 <= t < t1): return
    H, W = img.shape[:2]; lay = text_layer(txt, size, col); u = t - t0
    sc = 1.0 + 0.7 * max(0, 1 - u / .1) ** 2 + .025 * u          # slam in, then a slow creep
    sh = (0.5 - np.random.default_rng(int(t * 1000)).random(2)) * shake * max(0, 1 - u / .22)
    a = min(1, u / .04) * min(1, (t1 - t) / fade)
    paste_rgba(img, lay, W / 2 + sh[0], cy * H + sh[1], sc, a)

# ---------------- timeline ----------------
# (start, end, plate, plate offset s, zoom from, zoom to, focus x)
SHOTS = [
    (0.0, 2.0, 'lock', 1.2, 1.00, 1.10, .5),
    (2.0, 6.0, 'quantum', 0.4, 1.10, 1.00, .5),
    (6.0, 8.0, 'city', 0.3, 1.00, 1.10, .5),
    (8.0, 10.0, 'desks', 3.0, 1.05, 1.15, .45),
    (10.0, 10.5, 'city', 3.0, 1.25, 1.30, .3),
    (10.5, 11.0, 'quantum', 3.5, 1.30, 1.35, .5),
    (11.0, 11.5, 'desks', 3.6, 1.25, 1.30, .6),
    (11.5, 12.0, 'lock', 4.0, 1.30, 1.40, .5),
    (12.0, 16.0, 'museum', 1.0, 1.00, 1.06, .5),
    (16.0, 17.0, None, 0, 1, 1, .5),
    (17.0, 20.0, 'pedestal', 2.0, 1.00, 1.04, .5),
    (20.0, 24.0, 'rooftop', 0.0, 1.00, 1.05, .5),
    (24.0, 27.0, 'windows', 1.2, 1.10, 1.00, .5),
    (27.0, 31.0, 'rooftop', 3.0, 1.06, 1.06, .5),
    (31.0, 37.0, 'end', 0, 1, 1, .5),
]
# (t0, t1, text, y horiz, y vert, size h, size v, colour)
TEXTS = [
    (0.15, 0.95, 'THEY SAID', .50, .50, 110, 90, WHITE),
    (0.95, 1.98, 'UNBREAKABLE.', .50, .50, 150, 110, WHITE),
    (2.15, 3.9, 'THEN THE MACHINES', .78, .70, 104, 80, WHITE),
    (3.9, 5.95, 'WOKE UP.', .78, .70, 150, 120, YEL),
    (6.1, 7.95, '-65%', .50, .50, 300, 260, RED),
    (10.0, 11.95, 'EVERYONE SOLD.', .50, .50, 150, 104, WHITE),
    (12.3, 13.9, 'EVEN THE GRAILS', .80, .72, 120, 92, WHITE),
    (13.9, 15.95, 'WENT DARK.', .80, .72, 150, 116, WHITE),
    (17.6, 18.7, 'NOBODY TOLD', .80, .30, 120, 96, WHITE),
    (18.7, 19.95, 'THE CATS.', .80, .30, 160, 124, YEL),
    (20.6, 22.0, 'NEVER HERE', .22, .22, 120, 96, WHITE),
    (22.0, 23.95, 'FOR THE CHART.', .22, .22, 150, 104, YEL),
    (24.9, 26.6, 'WE STAYED.', .80, .74, 150, 120, WHITE),
    (27.0, 30.95, 'STILL WEIRD.', .22, .22, 190, 140, YEL),
]
HITS = [2.0, 6.0, 8.0, 9.05, 10.0, 10.5, 11.0, 11.5, 12.0, 17.0, 24.0, 27.0]
ROOF1 = [(10, 0.0, 1.0)]                                     # Beanie alone on the ledge
ROOF2 = [(1, -.26, .70), (7, -.13, .70), (10, 0.0, .70), (4, .13, .70), (2, .26, .70)]
PED = [(10, 0.0, 1.1)]

def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]

def fallback(name, W, H):
    g = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H)[:, None, None]
    g[:] = np.array([48, 22, 10]) * (1 - yy) + np.array([15, 13, 12]) * yy
    g = g.astype(np.uint8); cv2.putText(g, name, (40, 80), 0, 2, (90, 90, 90), 3); return g.astype(np.float32)

def plate(s, t, W, H):
    a, b, name, off, z0, z1, fx = s; u = (t - a) / (b - a)
    f = frame_at(name, off + (t - a))
    z = z0 + (z1 - z0) * (u * u * (3 - 2 * u))
    if f is None: f = fallback(name, 1344, 768)
    img, geo = cover(f, W, H, fx, .5, z)
    return img, geo, f.shape

IDLE = pet.IDLE
def idle_cell(t, ph): return IDLE[int((t + ph) / .16) % len(IDLE)]
_looks = {}
def cat_cell(n, t, ph):
    if n not in _looks: _looks[n] = pet.look_script(n * 7 + 3, 40, rate=.8)
    rc = pet.look_cell(_looks[n], t + ph)
    return idle_cell(t, ph) if rc == pet.FRONT else rc

LEDGE = 0.84   # ledge line in rooftop plate (fraction of plate height), tuned after H3
LEDGES = {'rooftop': (0.84, .82), 'pedestal': (0.80, .805)}   # (horizontal plate frac, vertical screen frac)
def draw_cats(img, t, geo, fshape, lst, plate='rooftop'):
    s, x0, y0 = geo; fh, fw = fshape[:2]; kx = fw / 1344.0; V = img.shape[0] > img.shape[1]
    for j, (n, dx, k) in enumerate(lst):
        if not V:
            X = (fw / 2 + dx * fw) * s - x0; Y = LEDGES[plate][0] * fh * s - y0; sc = 1.7 * kx * s * k
        else:
            X = img.shape[1] * (.5 + dx * 1.6); Y = img.shape[0] * LEDGES[plate][1]; sc = 1.7 * k * (1 if len(lst) == 1 else .95)
        ph = j * .37; rc = cat_cell(n, t, ph)
        tint = pet.scene_tint(img, X, Y, sc, .18)
        pet.draw(img, n, rc, X, Y, sc, tint=tint, glow=0.0, shadow=.75)

def snow(img, t, seed=5, n=260):
    H, W = img.shape[:2]; r = np.random.default_rng(seed)
    x = r.uniform(0, W, n); y0 = r.uniform(0, H, n); sp = r.uniform(.06, .2, n) * H; sz = r.integers(2, 6, n)
    for i in range(n):
        yy = int((y0[i] + sp[i] * t) % H); xx = int((x[i] + 30 * math.sin(t * .7 + i)) % W); q = int(sz[i])
        img[yy:yy + q, xx:xx + q] = img[yy:yy + q, xx:xx + q] * .3 + 235 * .7


# ---------------- fear & greed gauge (code, pixel style) ----------------
SEGC = [(60, 50, 235), (40, 130, 255), (40, 210, 255), (90, 210, 150), (70, 190, 60)]   # BGR: extreme fear .. extreme greed
def gauge_val(t):
    u = t - 8.0
    if u < .25: return 74 + 2 * math.sin(u * 60)                      # jittering in greed
    if u < 1.05:
        k = (u - .25) / .8; k = k * k * (3 - 2 * k) ** 1                 # accelerating fall
        return 74 + (7 - 74) * min(1, k * k * 1.0 + k * 0.0)
    w = u - 1.05; return 7 + 4 * math.exp(-w * 7) * math.sin(w * 26) * (1 if w < .6 else 0)  # bounce on the floor
def draw_gauge(img, t, V):
    H, W = img.shape[:2]; P = 4                                        # draw at 1/P res, upscale nearest = chunky pixels
    w, h = W // P, H // P; c = np.zeros((h, w, 3), np.uint8); a = np.zeros((h, w), np.uint8)
    cx, cy = w // 2, int(h * (.60 if not V else .46)); R = int((h * .34) if not V else (w * .40)); th = max(6, R // 5)
    for i, col in enumerate(SEGC):
        a0, a1 = 180 + i * 36 + 1.5, 180 + (i + 1) * 36 - 1.5
        cv2.ellipse(c, (cx, cy), (R, R), 0, a0, a1, col, th); cv2.ellipse(a, (cx, cy), (R, R), 0, a0, a1, 255, th)
    for k in range(0, 101, 5):                                          # ticks
        ang = math.radians(180 + k * 1.8); r0 = R - th // 2 - 3; r1 = r0 - (5 if k % 25 == 0 else 2)
        p0 = (int(cx + r0 * math.cos(ang)), int(cy + r0 * math.sin(ang))); p1 = (int(cx + r1 * math.cos(ang)), int(cy + r1 * math.sin(ang)))
        cv2.line(c, p0, p1, (200, 200, 200), 1); cv2.line(a, p0, p1, 255, 1)
    v = gauge_val(t); ang = math.radians(180 + v * 1.8); L = R - th - 4
    tip = (int(cx + L * math.cos(ang)), int(cy + L * math.sin(ang)))
    cv2.line(c, (cx, cy), tip, (0, 0, 0), 5); cv2.line(a, (cx, cy), tip, 255, 5)
    cv2.line(c, (cx, cy), tip, (255, 255, 255), 2)
    cv2.circle(c, (cx, cy), 6, (0, 0, 0), -1); cv2.circle(c, (cx, cy), 4, (255, 255, 255), -1); cv2.circle(a, (cx, cy), 6, 255, -1)
    C = cv2.resize(c, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32); A = cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)[..., None] / 255
    img[:] = img * (1 - A) + C * A
    n = int(round(v)); col = SEGC[min(4, max(0, int(v // 20)))]
    paste_rgba(img, text_layer(str(n), 170 if not V else 150, col), W / 2, cy * P + (95 if not V else 110), 1.0)
    paste_rgba(img, text_layer('FEAR & GREED INDEX', 54 if not V else 48, (230, 230, 230)), W / 2, (cy - R - th) * P - 40, 1.0)
    if t >= 9.05:
        u = t - 9.05; paste_rgba(img, text_layer('EXTREME FEAR.', 120 if not V else 96, RED), W / 2, cy * P + (215 if not V else 250), 1 + .6 * max(0, 1 - u / .1) ** 2)

def end_card(img, t, W, H, V):
    u = t - 31.0
    img[:] = np.array([15, 13, 12], np.float32)                  # site charcoal #0c0d0f
    L = logo_w(W * (.55 if not V else .82)); paste_rgba(img, L, W / 2, H * (.45 if not V else .45), 1 + .4 * max(0, 1 - u / .12) ** 2)
    if u > 1.0: paste_rgba(img, text_layer('STAY WEIRD.', 120 if not V else 104, YEL), W / 2, H * (.66 if not V else .58), 1 + .6 * max(0, 1 - (u - 1.0) / .12) ** 2)
    if u > 1.8: paste_rgba(img, text_layer('WEIRDCATS.XYZ', 64 if not V else 58, (235, 235, 235)), W / 2, H * (.80 if not V else .66), 1.0, min(1, (u - 1.8) / .3))
    if t > 35.4: img *= max(0, (36.9 - t) / 1.5) ** 1.3

def render(t, V):
    W, H = (1080, 1920) if V else (1920, 1080)
    s = shot_at(t); img = np.zeros((H, W, 3), np.float32)
    if s[2] is None: pass
    elif s[2] == 'end': end_card(img, t, W, H, V)
    else:
        img, geo, fs = plate(s, t, W, H)
        if s[2] in ('city', 'desks') or (s[2] == 'lock' and t > 10):       # red grade + chromatic jitter in the panic
            img[..., 2] = np.minimum(255, img[..., 2] * 1.12); img[..., 0] *= .9
        if s[2] == 'desks' and s[0] == 8.0:
            img = cv2.GaussianBlur(img, (0, 0), 3) * .38; draw_gauge(img, t, V)
            if 9.0 <= t < 9.2: sh = int(18 * (1 - (t - 9.0) / .2)); img = np.roll(img, sh, axis=0)
        if s[2] == 'rooftop':
            draw_cats(img, t, geo, fs, ROOF1 if t < 24 else ROOF2); snow(img, t)
        if s[2] == 'pedestal': draw_cats(img, t, geo, fs, PED, 'pedestal')
        if s[2] in ('windows',): snow(img, t, 9, 160)
        if s[2] == 'museum':                                   # spotlights shut off on the clicks, darkness creeps from the far end
            CL = (12.7, 13.5, 14.2, 14.8, 15.25, 15.6, 15.85); k = sum(1 for c in CL if t >= c)
            Hh, Ww = img.shape[:2]; yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
            r = np.sqrt(((xx - Ww / 2) / Ww) ** 2 + ((yy - Hh * .45) / Hh) ** 2)
            reach = k / len(CL) * .9
            m = np.clip((reach - r) / .08, 0, 1) if k else np.zeros_like(r)
            img *= (1 - .92 * m)[..., None] * (1 - .08 * k)
            if t >= 15.85: img *= max(0, (16.0 - t) / .15)
        if s[2] == 'pedestal' and t < 17.25: img *= (t - 17.0) / .25
    if t < .3: img *= t / .3
    for (a, b, txt, yh, yv, sh_, sv, col) in TEXTS:
        slam(img, t, a, b, txt, yv if V else yh, sv if V else sh_, col)
    for h0 in HITS:                                                         # white flash on the hits
        k = .5 if h0 in (2.0, 27.0) else (.12 if h0 == 17.0 else .22)
        if 0 <= t - h0 < .1: img += (255 - img) * k * (1 - (t - h0) / .1)
    if s[2] not in (None, 'end') and t >= 2.0:
        L = logo_w(W * (.13 if not V else .24)); m = int(W * .022)
        paste_rgba(img, L, m + L.shape[1] / 2, m + L.shape[0] / 2, 1.0, .85)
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
