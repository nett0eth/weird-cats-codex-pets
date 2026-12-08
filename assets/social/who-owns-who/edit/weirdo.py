# weirdo.py v2 : Weirdo head turns from GPT 3x3 sheets (same method as the cats' sheets). Cells: UL U UR / L F R / DL D DR.
import numpy as np, cv2
GD = '/home/user/wow/src/giro/'
C = 418
_S, _R = {}, {}
def _key(im):
    bg = np.median(np.concatenate([im[:5].reshape(-1, 3), im[:, :5].reshape(-1, 3), im[:, -5:].reshape(-1, 3)]), 0)
    near = (np.abs(im.astype(np.float32) - bg).max(2) < 9).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    cnt = np.bincount(lab.ravel()); big = set(np.nonzero(cnt > 250)[0]) - {0}
    return np.where(np.isin(lab, list(edge | big)) & (near > 0), 0, 255).astype(np.uint8), bg
def cells(name):
    if name in _S: return _S[name]
    sh = cv2.imread(GD + name + '.png')[:, :, :3]; out = {}
    raw = {(r, c): sh[r * C:(r + 1) * C, c * C:(c + 1) * C] for r in range(3) for c in range(3)}
    keyd = {k: _key(v) for k, v in raw.items()}
    ref = keyd[(1, 1)][0][C - 90:] > 0
    for k, im in raw.items():
        al, bg = keyd[k]; best = (1e9, 0, 0)
        if k != (1, 1):                                   # pin the torso: small shift that best matches the front cell's shoulders
            for dy in range(-10, 11):
                for dx in range(-14, 15):
                    m = np.roll(np.roll(al, dy, 0), dx, 1)[C - 90:] > 0
                    e = np.count_nonzero(m ^ ref) + 2 * (abs(dx) + abs(dy))
                    if e < best[0]: best = (e, dx, dy)
        _, dx, dy = best
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        im2 = cv2.warpAffine(im, M, (C, C), flags=cv2.INTER_NEAREST, borderValue=[float(x) for x in bg])
        al2 = cv2.warpAffine(al, M, (C, C), flags=cv2.INTER_NEAREST, borderValue=0)
        out[k] = (im2, np.dstack([im2, al2]))
    _S[name] = out; return out
def cellidx(lx, ly):
    q = lambda v: 0 if v < -.33 else (2 if v > .33 else 1)
    return (q(ly), q(lx))
def get(name, t, lx, ly, size, cut=True):
    k = (name, cellidx(lx, ly), size, cut)
    if k not in _R:
        if len(_R) > 500: _R.clear()
        src = cells(name)[k[1]][1 if cut else 0]
        f = size / C
        big = cv2.resize(src, (C * max(1, int(np.ceil(f))),) * 2, interpolation=cv2.INTER_NEAREST)     # crisp pixels: integer up, then area down
        _R[k] = (big if big.shape[0] == size else cv2.resize(big, (size, size), interpolation=cv2.INTER_AREA)).astype(np.float32)
    return _R[k]
