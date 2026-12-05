"""Weird Cats head-turn engine, Codex-Pet method.
GPT sheets are used at their native pixels (no regrid): hard cutout, flat colours, GPT fringe stripped,
every frame aligned on the body, body pinned through a minimum-difference seam, fringe (aura) redrawn by rule.
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

DARK = 70
SQ = lambda n: np.ones((n, n), bool)
CROSS = ndi.generate_binary_structure(2, 1)


FLOAT = 0.012   # detached parts this big (halo, loading ring over the head) stay with the cat


def token_info(tokp):
    """aura colours by side + solid mask of the token (100 grid)"""
    import collections
    a = np.asarray(Image.open(tokp).convert('RGBA'))[::8, ::8]
    al = a[..., 3] > 0
    er = ndi.binary_erosion(al, CROSS, border_value=0)
    aura = al & ~er & (a[..., :3].max(-1) >= 60)
    S = al & ~aura
    cnt = {k: collections.Counter() for k in ('left', 'right', 'top', 'bottom')}
    for y, x in zip(*np.where(aura)):
        nb = {k: 0 <= y + dy < 100 and 0 <= x + dx < 100 and S[y + dy, x + dx]
              for k, (dx, dy) in {'left': (1, 0), 'right': (-1, 0), 'top': (0, 1), 'bottom': (0, -1)}.items()}
        if sum(nb.values()) == 1:
            cnt[[k for k, v in nb.items() if v][0]][tuple(int(v) for v in a[y, x, :3])] += 1
    col = {k: c.most_common(1)[0][0] for k, c in cnt.items() if c}
    for k in ('left', 'right', 'top', 'bottom'):
        col.setdefault(k, col.get('bottom', (0, 180, 0)))
    pal = np.unique(a[S][:, :3], axis=0)
    if len(pal) > 64:
        # canon tokens (1-28) are soft upscales, off the grid: every one wears the RGB Classic aura,
        # and the palette is reduced to its common colours
        col = {'left': (252, 0, 0), 'right': (0, 4, 244), 'top': (12, 180, 4), 'bottom': (12, 180, 4)}
        q = (a[S][:, :3].astype(int) // 16) * 16 + 8
        u, n = np.unique(q, axis=0, return_counts=True)
        pal = u[np.argsort(-n)[:40]].astype(np.uint8)
    return col, S, pal


def cells_of(sheet):
    """the 9 figures of a 3x3 sheet, each as an RGBA crop of its grid cell"""
    a = np.asarray(Image.open(sheet).convert('RGBA'))
    n = a.shape[0] // 3
    return [a[(k // 3) * n:(k // 3 + 1) * n, (k % 3) * n:(k % 3 + 1) * n].copy() for k in range(9)]


def flatten(rgb, m):
    """remove anti-aliasing: non-flat pixels take the colour of the closest-coloured flat pixel nearby"""
    f = rgb.astype(np.float32)
    mx = ndi.maximum_filter(f, size=(3, 3, 1)); mn = ndi.minimum_filter(f, size=(3, 3, 1))
    flat = ((mx - mn).max(-1) < 28) & m
    out = rgb.copy()
    todo = m & ~flat
    ys, xs = np.where(todo)
    H, W = m.shape
    best = np.full(len(ys), 1e9, np.float32); bc = rgb[ys, xs].copy()
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if not (dy or dx): continue
            yy = np.clip(ys + dy, 0, H - 1); xx = np.clip(xs + dx, 0, W - 1)
            ok = flat[yy, xx]
            d = np.abs(f[yy, xx] - f[ys, xs]).sum(-1) + 6 * (abs(dy) + abs(dx))
            d[~ok] = 1e9
            b = d < best
            best[b] = d[b]; bc[b] = rgb[yy[b], xx[b]]
    out[ys, xs] = bc
    return out


def cutout(cell):
    """hard alpha, GPT fringe and outer slivers removed -> (rgb, solid mask)"""
    m = cell[..., 3] >= 128
    rgb = cell[..., :3].copy()
    lab, n = ndi.label(m)
    if n > 1:
        sz = ndi.sum(m, lab, range(1, n + 1)); m = np.isin(lab, np.where(np.asarray(sz) >= FLOAT * np.max(sz))[0] + 1)
    return rgb, m


def strip_fringe(rgb, m, p, col, tpal=None):
    """GPT fringe = fringe-coloured pixels within ~2.3 cells of the outside; thin outer slivers go with it.
    What is left of it deeper in (GPT sometimes draws the line inside the outline) becomes outline."""
    f = rgb.astype(np.float32)
    nrm = np.linalg.norm(f, axis=-1) + 1e-3
    like = np.zeros(m.shape, bool)
    for c in {tuple(v) for v in col.values()} | {(255, 0, 0), (0, 0, 255), (0, 170, 0), (0, 255, 0)}:
        c = np.array(c, np.float32)
        like |= ((f @ c) / (nrm * (np.linalg.norm(c) + 1e-3)) > 0.93) & (f.max(-1) >= DARK)
    dist = ndi.distance_transform_cdt(m, 'chessboard')
    S = m & ~(like & (dist <= 2.3 * p))
    k = max(3, int(round(p * 1.35)))
    So = ndi.binary_opening(S, SQ(k))
    lab, n = ndi.label(So)
    if n > 1:
        sz = ndi.sum(So, lab, range(1, n + 1)); So = np.isin(lab, np.where(np.asarray(sz) >= FLOAT * np.max(sz))[0] + 1)
    S = ndi.binary_dilation(So, SQ(3), iterations=max(1, int(p * .5)), mask=S)
    d2 = ndi.distance_transform_cdt(S, 'chessboard')
    thin = like & ~ndi.binary_opening(like, SQ(max(3, int(round(p * 1.7)))))
    if tpal is not None:      # never blacken a colour the cat itself wears (white fringe vs white eyes)
        d = np.abs(f[..., None, :] - tpal[None, None].astype(np.float32)).sum(-1).min(-1)
        thin &= d > 60
    rgb[S & thin & (d2 <= 3.6 * p)] = 0
    S0 = S.copy()
    # sub-cell notches and bumps on the silhouette (GPT pixels are not a perfect lattice)
    kc = max(3, int(round(p * .8)))
    S = ndi.binary_closing(np.pad(S, kc), SQ(kc))[kc:-kc, kc:-kc]
    lab, n = ndi.label(S)
    if n > 1:
        sz = ndi.sum(S, lab, range(1, n + 1)); S = np.isin(lab, np.where(np.asarray(sz) >= FLOAT * np.max(sz))[0] + 1)
    rgb[S & ~S0] = 0          # cells gained on the rim are outline
    return S


def body_shift(Sa, Sf, ytop, rng=40):
    """integer shift of frame mask Sa that best matches front mask Sf below ytop (coarse to fine)"""
    def score(dx, dy):
        B = np.roll(np.roll(Sa, dy, 0), dx, 1)[ytop:]
        return np.count_nonzero(B ^ Sf[ytop:]) + 0.5 * (abs(dx) + abs(dy))
    best = min(((score(dx, dy), dx, dy) for dy in range(-rng, rng + 1, 3) for dx in range(-rng, rng + 1, 3)))
    _, bx, by = best
    best = min(((score(dx, dy), dx, dy) for dy in range(by - 3, by + 4) for dx in range(bx - 3, bx + 4)))
    return best[1], best[2]


STEPS = (-4, -3, -2, -1, 0, 1, 2, 3, 4)


def seam(cost, y0, y1):
    """cheapest left-to-right path (one row per column, |dy|<=2) inside rows y0..y1"""
    c = cost[y0:y1].astype(np.float64); h, w = c.shape
    acc = np.zeros_like(c); bp = np.zeros((h, w), np.int8)
    acc[:, 0] = c[:, 0]
    for x in range(1, w):
        prev = acc[:, x - 1]
        cands = np.stack([np.roll(prev, s) + (abs(s) * 0.02) for s in STEPS])
        for i, s in enumerate(STEPS):
            if s > 0: cands[i, :s] = 1e18
            if s < 0: cands[i, s:] = 1e18
        j = cands.argmin(0); acc[:, x] = c[:, x] + cands[j, np.arange(h)]; bp[:, x] = j
    y = int(acc[:, -1].argmin()); total = acc[y, -1]; path = np.zeros(w, int)
    for x in range(w - 1, -1, -1):
        path[x] = y + y0
        if x: y = y - STEPS[bp[y, x]]
    return path, total


def aura(S, col, w):
    def sh(dx, dy):
        o = np.zeros_like(S)
        H, W = S.shape
        o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = S[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
        return o
    out = np.zeros(S.shape + (4,), np.uint8)
    out[sh(0, -w) & ~S] = (*col['top'], 255)
    out[sh(0, w) & ~S] = (*col['bottom'], 255)
    out[sh(-w, 0) & ~S] = (*col['left'], 255)
    out[sh(w, 0) & ~S] = (*col['right'], 255)
    return out


def build(tokp, sheets, order, front=(0, 4), log=None):
    """sheets: list of sheet paths; order: list of (sheet index, cell) after the front frame"""
    col, tS, tpal = token_info(tokp)
    raw = [cells_of(s) for s in sheets]
    keys = [front] + list(order)
    cut = {}
    # cell (GPT pixel) size from the body width ratio to the token (token cell = 1)
    tys = np.where(tS.any(1))[0]; tw = np.ptp(np.where(tS[tys.max() - 8])[0]) + 1
    for k in dict.fromkeys(keys):
        rgb, m = cutout(raw[k[0]][k[1]])
        cut[k] = [rgb, m]
    fm = cut[front][1]; fys = np.where(fm.any(1))[0]
    gw = np.ptp(np.where(fm[fys.max() - int(8 * (np.ptp(fys) / np.ptp(tys)))])[0]) + 1
    p = gw / tw                                  # native px per token cell
    for k in cut:
        cut[k].append(strip_fringe(cut[k][0], cut[k][1], p, col, tpal))
    frgb, _, fS = cut[front]
    ys = np.where(fS.any(1))[0]; top, bot = ys.min(), ys.max()
    # neck = narrowest row in the middle part of the figure
    wd = np.array([np.count_nonzero(fS[y]) for y in range(top, bot + 1)])
    # ignore tail: width of the run containing the body centre column
    cx = int(np.where(fS[bot - int(3 * p):bot].any(0))[0].mean()) if fS[bot - int(3 * p):bot].any() else fS.shape[1] // 2
    def runw(y):
        r = fS[y]; 
        if not r[cx]: return 10 ** 6
        l = cx; 
        while l > 0 and r[l - 1]: l -= 1
        rr = cx
        while rr < len(r) - 1 and r[rr + 1]: rr += 1
        return rr - l + 1
    hh = bot - top
    cand = range(top + int(hh * .40), top + int(hh * .75))
    neck = min(cand, key=lambda y: (runw(y), -y))
    out = []; qa = []
    H, W = fS.shape
    for k in keys:
        rgb, _, S = cut[k]
        if k == front:
            C = frgb.copy(); CS = fS.copy(); sc = 0.0; dx = dy = 0
        else:
            dx, dy = body_shift(S, fS, neck + int(2 * p))
            rgb = np.roll(np.roll(rgb, dy, 0), dx, 1); S = np.roll(np.roll(S, dy, 0), dx, 1)
            diff = (np.abs(rgb.astype(int) - frgb.astype(int)).sum(-1) > 60) & (S | fS)
            diff |= S ^ fS
            cost = diff.astype(float)
            # prefer cutting low enough to keep the whole turned head; never inside the head area of the frame
            path, sc = seam(cost, neck - int(1 * p), min(H - 2, neck + int(16 * p)))
            yy = np.arange(H)[:, None]
            above = yy < path[None, :]
            C = np.where(above[..., None], rgb, frgb); CS = np.where(above, S, fS)
        lab, n = ndi.label(CS)
        if n > 1:
            sz = ndi.sum(CS, lab, range(1, n + 1)); CS = np.isin(lab, np.where(np.asarray(sz) >= FLOAT * np.max(sz))[0] + 1)
        kc = max(3, int(round(p * 1.5)))
        CL = ndi.binary_closing(np.pad(CS, kc), SQ(kc))[kc:-kc, kc:-kc]
        C = C.copy(); C[CL & ~CS] = 0; CS = CL       # narrow channels (tail/body, chin/chest) are outline, never fringe
        F = aura(CS, col, max(2, int(round(p))))
        F[CS, :3] = C[CS]; F[CS, 3] = 255
        out.append(F); qa.append({'key': list(k), 'dx': int(dx), 'dy': int(dy), 'seam': float(sc)})
    if log is not None: log.update({'p': float(p), 'neck': int(neck), 'frames': qa})
    return out


def strip_png(frames, path, pad=6, scale=0.5):
    """common crop for all frames, horizontal strip"""
    al = np.any([f[..., 3] > 0 for f in frames], 0)
    ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
    y0, y1, x0, x1 = ys.min() - pad, ys.max() + 1 + pad, xs.min() - pad, xs.max() + 1 + pad
    y0 = max(y0, 0); x0 = max(x0, 0)
    fr = [f[y0:y1, x0:x1] for f in frames]
    def down(f):
        im = Image.fromarray(f, 'RGBA').convert('RGBa')
        return np.asarray(im.resize((round(f.shape[1] * scale), round(f.shape[0] * scale)), Image.LANCZOS).convert('RGBA'))
    if scale != 1: fr = [down(f) for f in fr]
    h, w = fr[0].shape[:2]
    st = Image.new('RGBA', (w * len(fr), h))
    for i, f in enumerate(fr): st.paste(Image.fromarray(f, 'RGBA'), (i * w, 0))
    st.save(path); return w, h


# clockwise from up, sheet 1 only (page-mascot skill: 8 directions + front)
D8 = [(0, 1), (0, 2), (0, 5), (0, 8), (0, 7), (0, 6), (0, 3), (0, 0)]

if __name__ == '__main__':
    td, d1, od = map(Path, sys.argv[1:4]); od.mkdir(parents=True, exist_ok=True)
    allqa = {}
    for i in sys.argv[4:]:
        log = {}
        fr = build(td / f'{i}.png', [d1 / f'{i}.png'], D8, log=log)
        log['w'], log['h'] = strip_png(fr, od / f'{i}.png')
        allqa[i] = log
        print(i, round(log['p'], 2), log['neck'], [(f['dx'], f['dy'], f['seam']) for f in log['frames']], flush=True)
    json.dump(allqa, open(od / 'qa.json', 'w'))
