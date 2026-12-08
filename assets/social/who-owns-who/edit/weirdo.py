# weirdo.py : Token 48 Weirdo busts with a small rig: head layer shifts on the art's fine grid, pupils slide inside the eye rings.
import numpy as np, cv2
from PIL import Image
WD = '/home/user/wow/src/weirdos/'
U = 13                                     # fine grid of the art, px in 1254 space
# split y (head above), eyes [(cx, cy, pupil r, ring r)]
RIG = {
    'beans': (875, [(636, 640, 30, 62), (856, 644, 28, 58)]),
    '01': (1005, [(605, 705, 0, 0), (860, 700, 0, 0)]),
    '02': (985, [(620, 680, 70, 105), (905, 685, 55, 80)]),
    '03': (1040, [(597, 632, 85, 135), (912, 625, 80, 125)]),
    '05': (1040, [(615, 650, 70, 115), (912, 672, 62, 100)]),
    '06': (880, [(548, 585, 65, 110), (868, 585, 62, 100), (718, 350, 45, 85)]),
    '04': (890, []), '07': (1010, []), '08': (930, []),
}
_F, _E = {}, {}
def _key(im):
    bg = np.median(np.concatenate([im[:6].reshape(-1, 3), im[:, :6].reshape(-1, 3), im[:, -6:].reshape(-1, 3)]), 0)
    near = (np.abs(im.astype(np.float32) - bg).sum(2) < 46).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[:, 0], lab[:, -1]]))) - {0}
    cnt = np.bincount(lab.ravel()); big = set(np.nonzero(cnt > 1500)[0]) - {0}      # halo / bubble interiors too
    return np.where(np.isin(lab, list(edge | big)) & (near > 0), 0, 255).astype(np.uint8)
def frames(name):
    if name not in _F:
        if name in ('beans', 'mika'):
            g = Image.open(WD + name + '.gif'); fs = []
            for i in range(g.n_frames):
                g.seek(i); a = cv2.cvtColor(np.array(g.convert('RGB')), cv2.COLOR_RGB2BGR)
                fs.append(cv2.resize(a, (1254, 1254), interpolation=cv2.INTER_NEAREST))
        else: fs = [cv2.imread(WD + name + '.png')[:, :, :3]]
        _F[name] = [(f, _key(f)) for f in fs]
    return _F[name]
def _eyes(name, i):
    """per eye: (pupil mask, interior mask, ring colour, bbox)"""
    k = (name, i)
    if k in _E: return _E[k]
    im = frames(name)[i][0]; out = []
    for (cx, cy, rp, rr) in RIG[name][1]:
        if rp == 0: continue
        x0, y0, x1, y1 = cx - rr, cy - rr, cx + rr, cy + rr; reg = im[y0:y1, x0:x1].astype(np.int32)
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - cx, yy - cy)
        dark = reg.max(2) < 70
        pup = dark & (d <= rp)
        col = (reg.max(2) - reg.min(2) > 90) & (d <= rr)          # saturated ring
        if pup.sum() < 200 or col.sum() < 200: continue         # closed eye (blink frame)
        c = np.median(reg[col], 0)
        ring = (np.abs(reg - c).sum(2) < 90) & (d <= rr)
        out.append((pup, pup | ring, c.astype(np.uint8), (x0, y0, x1, y1)))
    _E[k] = out; return out
def pose(name, t, lx=0.0, ly=0.0, cut=True):
    """lx, ly in [-1, 1]: where the Weirdo looks. Returns BGRA float32 1254 (cut) or BGR with its own background."""
    fs = frames(name); i = int(t / .31) % len(fs); im, al = fs[i]; im = im.copy()
    ex = int(round(lx * 2)) * U; ey = int(round(ly * 1.5)) * U
    for pup, inner, c, (x0, y0, x1, y1) in _eyes(name, i):
        reg = im[y0:y1, x0:x1]; reg[pup] = c
        sh = np.zeros_like(pup); h, w = pup.shape
        ys, xs = np.nonzero(pup); ys2 = ys + ey; xs2 = xs + ex; ok = (ys2 >= 0) & (ys2 < h) & (xs2 >= 0) & (xs2 < w)
        sh[ys2[ok], xs2[ok]] = True; sh &= inner
        reg[sh] = (0, 0, 0)
    sy = RIG[name][0]; dx = int(round(lx * 3)) * U; dy = max(0, int(round(ly))) * U
    if cut:
        full = np.dstack([im, al]); out = np.zeros_like(full); out[sy:] = full[sy:]
        head = full[:sy]
    else:
        out = im.copy(); bg = im[4, 4]
        head = np.dstack([im[:sy], al[:sy]])
        out[:sy][al[:sy] > 0] = bg
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    hs = cv2.warpAffine(head, M, (1254, sy + dy), flags=cv2.INTER_NEAREST, borderValue=0)
    m = hs[..., 3] > 0
    if cut: out[:sy + dy][m] = hs[m]
    else: out[:sy + dy][m] = hs[..., :3][m]
    return out.astype(np.float32)
_R = {}
def get(name, t, lx, ly, size, cut=True):
    k = (name, int(t / .31) % len(frames(name)), int(round(lx * 3)), int(round(lx * 2)), int(round(ly * 1.5)), int(round(ly)), size, cut)
    if k not in _R:
        if len(_R) > 400: _R.clear()
        _R[k] = cv2.resize(pose(name, t, lx, ly, cut), (size, size), interpolation=cv2.INTER_AREA)
    return _R[k]
