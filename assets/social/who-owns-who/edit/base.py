import os, sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
S = '/home/user/wow/'
FPS = 30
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

