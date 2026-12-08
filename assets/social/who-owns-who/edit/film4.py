# film4.py : WHO OWNS WHO? v4. The Weirdos are the collection's own pixel characters (Token 48), no realistic humans.
import sys, os, math
import numpy as np, cv2
from PIL import Image
import film, film3
from film import *
from film3 import rain, sh_aerial, sh_street
WD = S + 'src/weirdos/'
_C = {}
def _key(im):
    """bust cut out of its flat background: flood from the border, particles of the aura stay."""
    h, w = im.shape[:2]; bg = np.median(np.concatenate([im[:6].reshape(-1, 3), im[:, :6].reshape(-1, 3), im[:, -6:].reshape(-1, 3)]), 0)
    near = (np.abs(im.astype(np.float32) - bg).sum(2) < 46).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(edge)) & (near > 0)
    a = np.where(bgm, 0, 255).astype(np.uint8)
    return np.dstack([im, a]).astype(np.float32)
def frames(name):
    if name in _C: return _C[name]
    if name in ('beans', 'mika'):
        g = Image.open(WD + name + '.gif'); fs = []
        for i in range(g.n_frames):
            g.seek(i); a = cv2.cvtColor(np.array(g.convert('RGB')), cv2.COLOR_RGB2BGR)
            fs.append(cv2.resize(a, (1254, 1254), interpolation=cv2.INTER_NEAREST))
    else: fs = [cv2.imread(WD + name + '.png')[:, :, :3]]
    _C[name] = (fs, [_key(f) for f in fs]); return _C[name]
def wframe(name, t, cut=True):
    fs, ks = frames(name); L = ks if cut else fs
    return L[int(t / .31) % len(L)]
_R = {}
def bust(name, t, hpx):
    i = int(t / .31) % len(frames(name)[1]); k = (name, i, hpx)
    if k not in _R: _R[k] = cv2.resize(frames(name)[1][i], (hpx, hpx), interpolation=cv2.INTER_AREA)
    return _R[k]
def put(img, lay, cx, bottom):
    h, w = lay.shape[:2]; x0 = int(cx - w / 2); y0 = int(bottom - h)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = s[..., 3:4] / 255
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + s[..., :3] * a

T.clear(); T.update(aerial=0.0, street=2.4, quick=4.8, doorway=7.2, weirdos=9.6, lineup=16.8, close=19.2, pick=21.6, desk=24.0, who=26.4, reveal=30.0, end=34.8)

# (weirdo, room, pet, weirdo side)
CAST = [('beans', 'clean_neon', 10, 0), ('02', 'clean_gamer', 2, 1), ('01', 'clean_jungle', 6, 0), ('05', 'clean_gold', 5, 1)]
def sh_weirdos(t):
    a = T['weirdos']; d = 1.8; i = min(3, int((t - a) / d)); b = a + i * d; u = (t - b) / d
    name, rm, n, side = CAST[i]
    img = room(rm, W, H, .5, .62, 1.12 + .04 * u) * .5
    hpx = 900; wx = W * (.29 if side == 0 else .71); k = max(0, 1 - (t - b) / .16)
    bob = 6 * round(math.sin((t - b) * 4.2))
    put(img, bust(name, t - b, hpx), wx, H + 40 + bob + 500 * k * k)
    px = W * (.73 if side == 0 else .27); py = H * .95; sc = 3.4
    key = 'v%d' % i; hx, hy = wx, H * .42
    if key not in HEADS: HEADS[key] = Head(n, lambda tt: ((hx, hy) if tt < b + 1.05 else None), b - 1.0, lag=0, step=1 / 9, start=8)
    rc = HEADS[key].cell(t, px, py - 120 * sc)
    if rc == pet.FRONT: rc = idle(t, i * .3)
    pet.draw(img, n, rc, px, py, sc, glow=0.0, shadow=.7)
    return img

LINE = ['03', '02', 'beans', '05', '01']
def sh_lineup(t):
    a = T['lineup']; img = np.zeros((H, W, 3), np.float32) + np.array([38, 19, 11], np.float32)
    order = [2, 1, 3, 0, 4]
    for j in [0, 4, 1, 3, 2]:
        t0 = a + .12 * order.index(j); 
        if t < t0: continue
        k = max(0, 1 - (t - t0) / .14); hp = 540 if j != 2 else 640
        put(img, bust(LINE[j], t - a + j * .1, hp), W * (.5 + (j - 2) * .19), H + 20 + 400 * k * k + 5 * round(math.sin((t - a) * 4 + j)))
    return punch(img, 1 + .03 * (t - a) / 2.4, .5, .6)

GRID = ['01', '02', '03', '06', '05', 'beans', '07', '08']
def tile(name, t, s):
    k = ('t', name, int(t / .31) % len(frames(name)[0]), s)
    if k not in _R: _R[k] = cv2.resize(frames(name)[0][k[2]], (s, s), interpolation=cv2.INTER_AREA).astype(np.float32)
    return _R[k]
PICKS = [1, 6, 3, 4, 0, 7, 2, 5]
def gpos(j, s=380, gap=30):
    c, r = j % 4, j // 4; x0 = (W - 4 * s - 3 * gap) / 2
    return int(x0 + c * (s + gap)), int(50 if r == 0 else H - 50 - s)
def sh_pick(t):
    a = T['pick']; img = np.zeros((H, W, 3), np.float32) + CHAR; s = 380
    npk = min(8, int((t - a) / .15) + 1)
    for j, nm in enumerate(GRID):
        x, y = gpos(j); tl = tile(nm, t, s); picked = j in PICKS[:npk]
        img[y:y + s, x:x + s] = tl * (1.0 if picked else .38)
        if picked: cv2.rectangle(img, (x - 6, y - 6), (x + s + 5, y + s + 5), YEL, 12)
    pts = [(a - .15, W / 2, H / 2)] + [(a + .15 * i, gpos(j)[0] + s * .55, gpos(j)[1] + s * .6) for i, j in enumerate(PICKS)]
    c = path_pts(pts + [(a + 2.4, pts[-1][1], pts[-1][2])])(t); cursor(img, c[0], c[1], 8)
    return img

SHOP = ['05', '02', '03']
def weirdo_view(t):
    """what the cat has on its monitor: it is browsing Weirdos and stops on one."""
    a, w0 = T['desk'], T['who']; s = 820
    i = min(2, int((t - a) / .8)); t0 = a + i * .8
    img = np.zeros((850, 820, 3), np.float32) + np.array([38, 19, 11], np.float32)
    k = max(0, 1 - (t - t0) / .12); tl = tile(SHOP[i], t, 760)
    x = int(30 + 500 * k * k); ww = min(760, 820 - x)
    img[45:805, x:x + ww] = tl[:, :ww]
    if t < w0: cx = 700; cy = 760 - 30 * abs(math.sin((t - a) * math.pi / .8))
    else:
        u = ease((t - w0) / .7); cx = lerp(700, 430, u); cy = lerp(760, 470, u)
        if t > w0 + .8: cv2.rectangle(img, (22, 37), (798, 813), YEL, 18)
    cursor(img, cx, cy, 9)
    return img, (cx - 410) / 290

film.human_view = weirdo_view
film.ORDER[:] = ['aerial', 'street', 'quick', 'doorway', 'weirdos', 'lineup', 'close', 'pick', 'desk', 'who', 'reveal', 'end']
film.FN.update(aerial=sh_aerial, street=sh_street, weirdos=sh_weirdos, lineup=sh_lineup, pick=sh_pick)
film.TEXTS[:] = [
    (0.5, 2.3, 'IN THE DISTRICT', .84, 140, WHITE),
    (2.6, 4.7, 'EVERY CAT HAS A ROOM', .84, 140, YEL),
    (7.4, 8.3, 'AND EVERY ROOM', .16, 120, WHITE),
    (8.3, 9.5, 'HAS A WEIRDO', .16, 150, YEL),
    (9.6, 11.35, 'MEET THE WEIRDOS', .085, 130, YEL),
    (17.0, 19.1, 'THEY THINK THEY OWN THE CATS', .14, 104, WHITE),
    (19.6, 21.5, 'THE CATS DISAGREE', .14, 150, YEL),
    (22.8, 23.95, 'THE CATS PICKED THEM', .50, 150, YEL),
    (24.5, 26.3, 'NOW LOOK AGAIN', .90, 110, WHITE),
    (26.4, 29.95, 'WHO OWNS WHO?', .935, 130, YEL),
    (30.4, 32.3, 'THE REVEAL IS WAITING', .20, 130, WHITE),
    (32.4, 34.7, 'THE CATS ARE STILL CHOOSING', .20, 116, YEL),
]
film.HITS[:] = [2.4, 4.8, 7.2, 9.6, 11.4, 13.2, 15.0, 16.8, 19.2, 21.6, 22.8, 26.4, 27.2, 30.0, 34.8]
_r0 = film3._r0
def render(t):
    img = _r0(t)
    if t < 4.8: rain(img, t)
    return img
film.render = render

if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = []; dv = 3
        for t in ts:
            HEADS.clear(); im = np.clip(render(t), 0, 255).astype(np.uint8); im = cv2.resize(im, (W // dv, H // dv), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{t:.2f}", (6, H // dv - 10), 0, .7, (0, 255, 255), 2); tiles.append(im)
        while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]), [1, 85]); sys.exit()
    if sys.argv[1] == 'cover':
        cv2.imwrite(sys.argv[2], np.clip(render(28.3), 0, 255).astype(np.uint8)); sys.exit()
    out = sys.argv[2]; a = int(sys.argv[3]); b = int(sys.argv[4])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
