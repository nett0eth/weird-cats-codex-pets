"""Weird Cats reveal refine v7: head-turn frames snapped to the token's own pixel grid and palette.
Frame 0 is the real token. Other frames: GPT frame (from the v6 strip, native px) -> 100-grid majority vote
over the token palette; cells GPT did not change keep the token's real pixels; aura redrawn by the canon rule."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REV = Path('/home/user/rev/reveal-1011'); TOK = Path('/home/user/data/tok')
B = {o['id']: o for o in json.load(open(REV / 'tools/build.json'))}
AURAS = {
 'RGB Classic': dict(left='#FC0000', right='#0004F4', top='#0CB404', bottom='#0CB404'),
 'Inverted CMY': dict(left='#F8F808', right='#08E8F8', top='#F808F8', bottom='#F8F808'),
 'Vaporwave': dict(left='#F808F8', right='#0858F8', top='#08E8F8', bottom='#08E8F8'),
 'Acid': dict(left='#F8F808', right='#08F8F8', top='#58F808', bottom='#08F838'),
 'Inferno': dict(left='#F80808', right='#F8F808', top='#F89808', bottom='#F8E808'),
 'Ice': dict(left='#F8F8F8', right='#0868F8', top='#08F8F8', bottom='#0868F8'),
 'Ultraviolet': dict(left='#F808C8', right='#0828F8', top='#FF49CF', bottom='#0818F8'),
 'Toxic': dict(left='#48F808', right='#FF49CF', top='#88F808', bottom='#FF49CF'),
 'Sunset': dict(left='#F80808', right='#FF49CF', top='#F89808', bottom='#FF49CF'),
 'Electric': dict(left='#08E8F8', right='#A8F808', top='#08F8F8', bottom='#B8F808'),
 'Candy': dict(left='#F888F8', right='#08F8F8', top='#F888F8', bottom='#08E8F8'),
 'Golden': dict(left='#F8E808', right='#F80808', top='#F8A808', bottom='#F80808'),
 'Plasma': dict(left='#F808C8', right='#FF49CF', top='#FF49CF', bottom='#F808C8'),
 'Ghost': dict(left='#F8F8F8', right='#08F8F8', top='#28F8F8', bottom='#08F8F8'),
 'Ocean': dict(left='#08F8F8', right='#0848F8', top='#0858F8', bottom='#0858F8'),
 'Radioactive': dict(left='#C8F808', right='#08F8F8', top='#08F808', bottom='#08F8F8'),
}
hx = lambda s: np.array([int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255], np.uint8)


def shift(m, dx, dy):
    o = np.zeros_like(m); H, W = m.shape
    o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = m[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
    return o


def aura_layer(s, c):
    out = np.zeros(s.shape + (4,), np.uint8)
    below = shift(s, 0, 1) & ~s
    out[shift(s, 0, -1) & ~s] = hx(c['top']); out[below] = hx(c['bottom'])
    out[shift(s, -1, 0) & ~s] = hx(c['left']); out[shift(s, 1, 0) & ~s] = hx(c['right'])
    out[below & (shift(below, 1, 0) | shift(below, -1, 0))] = hx(c['bottom'])
    return out


def with_aura(px200, col):
    """px200: 200x200 RGBA solid only -> adds 1-cell (100 grid) aura behind"""
    s = px200[..., 3] > 0
    s100 = s.reshape(100, 2, 100, 2).any(axis=(1, 3))
    fr = np.kron(aura_layer(s100, col), np.ones((2, 2, 1), np.uint8))
    fr[s] = px200[s]
    return fr


def token_canon(i):
    col = AURAS['RGB Classic']
    a = np.asarray(Image.open(TOK / f'images/{i}.png').convert('RGBA')).astype(np.float32)
    blk = a.reshape(100, 8, 100, 8, 4)[:, 2:6, :, 2:6].transpose(0, 2, 1, 3, 4).reshape(100, 100, 16, 4)
    med = np.median(blk, 2)
    al = med[..., 3] >= 128
    rgb = med[..., :3]
    ac = np.array([hx(v)[:3] for v in col.values()], np.float32)
    da = np.abs(rgb[:, :, None] - ac[None, None]).sum(-1).min(-1)
    s = al.copy()
    for _ in range(2):                                   # aura = aura-coloured cells on the rim
        rim = s & ~ndi.binary_erosion(s, ndi.generate_binary_structure(2, 1))
        s &= ~(rim & (da < 170) & (rgb.max(-1) >= 70))
    q = (np.round(rgb / 8) * 8).clip(0, 255).astype(np.uint8)
    u, n = np.unique(q[s], axis=0, return_counts=True)
    pal = u[n >= 4]
    if len(pal) > 48: pal = u[np.argsort(-n)[:48]]
    d = np.abs(q.astype(np.int32)[:, :, None] - pal[None, None].astype(np.int32)).sum(-1)
    px = np.zeros((100, 100, 4), np.uint8); px[..., :3] = pal[d.argmin(-1)]; px[..., 3] = 255; px[~s] = 0
    solid = np.kron(px, np.ones((2, 2, 1), np.uint8))
    t = with_aura(solid, col)
    return t, solid, col, 'RGB Classic', True


def token(i):
    meta = json.load(open(TOK / f'metadata/{i}.json'))
    an = next(a['value'] for a in meta['attributes'] if a['trait_type'] == 'Aura')
    col = AURAS[an]
    t = np.asarray(Image.open(TOK / f'images/{i}.png').convert('RGBA'))[2::4, 2::4].copy()
    ac = np.array([hx(v)[:3] for v in col.values()])
    isa = (t[..., :3][..., None, :] == ac[None, None]).all(-1).any(-1) & (t[..., 3] > 0)
    # aura = aura-coloured cells the rule reproduces
    s = (t[..., 3] > 0) & ~isa
    for _ in range(3):
        rule = with_aura(np.where(s[..., None], t, 0), col)
        fake = isa & ~s & ~((rule == t).all(-1))      # aura colour, but not where the rule puts aura: solid
        if not fake.any(): break
        s |= fake
    solid = np.where(s[..., None], t, 0)
    ok = bool((with_aura(solid, col) == t).all())
    return t, solid, col, an, ok


def regrid(frame, pal, ph, G=100):
    """frame: box x box RGBA solid-only; pal: Px3; -> GxG label map (-1 empty) + purity"""
    box = frame.shape[0]
    rgb = frame[..., :3].astype(np.int32); m = frame[..., 3] >= 128
    d = np.abs(rgb[:, :, None, :] - pal[None, None].astype(np.int32)).sum(-1)
    lab = d.argmin(-1); lab[~m] = len(pal)
    votes = []
    P = 40; lab = np.pad(lab, P, constant_values=len(pal))
    bx = (P + ph[0], P + ph[1], P + ph[0] + box, P + ph[1] + box)
    for k in range(len(pal) + 1):
        pl = Image.fromarray((lab == k).astype(np.float32))
        votes.append(np.asarray(pl.resize((G, G), Image.BOX, box=bx)))
    v = np.stack(votes, -1)
    L = v.argmax(-1); pur = v.max(-1)
    L[L == len(pal)] = -1
    return L, pur


def strip_solid(i, col):
    b = B[i]; box = b['box']
    st = np.asarray(Image.open(REV / f'strips/{i}.png').convert('RGBA'))
    ac = np.array([hx(v)[:3] for v in col.values()] + [[252, 0, 0], [0, 4, 244], [12, 180, 4]])
    out = []
    for k in range(9):
        f = st[:, k * box:(k + 1) * box].copy()
        al = f[..., 3] > 0
        isa = (f[..., :3][..., None, :] == ac[None, None]).all(-1).any(-1) & al
        w = max(2, int(round(box / 100))) + 1
        near = ndi.distance_transform_cdt(np.pad(al & ~isa, 1), 'chessboard')[1:-1, 1:-1]   # dist inside solid
        dist_out = ndi.distance_transform_cdt(~np.pad(al & ~isa, 1), 'chessboard')[1:-1, 1:-1]
        ring = isa & (dist_out <= w)
        f[ring] = 0
        out.append(f)
    return out


CROSS = ndi.generate_binary_structure(2, 1)
SQ3 = np.ones((3, 3), bool)


def labels(frame, pal):
    d = np.abs(frame[..., :3].astype(np.int32)[:, :, None] - pal[None, None].astype(np.int32)).sum(-1)
    L = d.argmin(-1); L[frame[..., 3] < 128] = len(pal); return L


def lattice_phase(lab, c, near, rows=None):
    """GPT pixel lattice phase from where colour edges fall (mod cell size); returned within +-c/2 of `near`"""
    out = []
    for ax in (1, 0):
        l = lab if rows is None else lab[rows[0]:rows[1]]
        e = np.diff(l, axis=ax) != 0
        pos = np.where(e)[ax] + 1.0
        h, _ = np.histogram(pos % c, bins=24, range=(0, c))
        h = h + np.roll(h, 1) + np.roll(h, -1)
        ph = (h.argmax() + .5) * c / 24
        n = near[0 if ax == 1 else 1]
        ph = ph + c * np.round((n - ph) / c)
        out.append(float(ph))
    return out


def vote(lab, npal, box, ph):
    P = 120; lab = np.pad(lab, P, constant_values=npal)
    bx = (P + ph[0], P + ph[1], P + ph[0] + box, P + ph[1] + box)
    v = np.stack([np.asarray(Image.fromarray((lab == k).astype(np.float32)).resize((100, 100), Image.BOX, box=bx)) for k in range(npal + 1)], -1)
    L = v.argmax(-1); pur = v.max(-1); L[L == npal] = -1
    return L, pur


SQ2 = np.ones((2, 2), bool)


def iso_mask(L):
    same = np.zeros(L.shape, bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx: same |= (np.roll(np.roll(L, dy, 0), dx, 1) == L)
    return (L >= 0) & ~same


def clean(L, pal, acols, rimok=None, isok=None):
    """silhouette: one-cell bumps cut, one-cell notches and pinholes closed as outline, lone parts dropped;
    inside: lone cells take the colour around them (unless the token itself has lone cells of that colour);
    rim cells become outline"""
    dark = int(np.abs(pal.astype(int)).sum(-1).argmin())
    isdark = pal.max(-1) < 70
    L = L.copy()
    s = L >= 0
    so = ndi.binary_opening(s, SQ2)
    L[s & ~so] = -1; s = so
    sc = ndi.binary_closing(np.pad(s, 2), SQ2)[2:-2, 2:-2]
    L[sc & ~s] = dark; s = sc
    lab, n = ndi.label(s)
    if n > 1:
        sz = ndi.sum(s, lab, range(1, n + 1)); keep = np.isin(lab, np.where(np.asarray(sz) >= 0.012 * np.max(sz))[0] + 1)
        L[s & ~keep] = -1; s = keep
    holes = ndi.binary_fill_holes(s) & ~s
    hl, hn = ndi.label(holes)
    if hn:
        hs = ndi.sum(holes, hl, range(1, hn + 1))
        tiny = np.isin(hl, np.where(np.asarray(hs) <= 3)[0] + 1)
        L[tiny] = dark; s = L >= 0
    for _ in range(2):
        iso = iso_mask(L)
        if isok is not None: iso &= ~isok[np.clip(L, 0, None)]
        ys, xs = np.where(iso)
        for y, x in zip(ys, xs):
            nb = L[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].ravel(); nb = nb[nb >= 0]
            v, c = np.unique(nb, return_counts=True)
            c[v == L[y, x]] = 0
            if c.max() > 0: L[y, x] = v[c.argmax()]
    # pockets of aura colour stuck right under the outline (what is left of GPT's fringe when the cat wears that colour)
    if acols is not None and len(acols) == len(pal) and acols.any():
        dist = ndi.distance_transform_cdt(np.pad(s, 1), 'chessboard')[1:-1, 1:-1]
        for a in np.where(acols)[0]:
            cl, cn = ndi.label(L == a, SQ3)
            if not cn: continue
            sz = np.asarray(ndi.sum(L == a, cl, range(1, cn + 1))); md = np.asarray(ndi.minimum(dist, cl, range(1, cn + 1)))
            for j in np.where((sz <= 14) & (md <= 3) & (sz < 0.5 * sz.max()))[0]:
                comp = cl == j + 1
                ring = ndi.binary_dilation(comp, SQ3) & ~comp
                if isdark[np.clip(L[ring], 0, None)][L[ring] >= 0].mean() >= (0.6 if sz[j] <= 4 else 1): L[comp] = dark     # walled in by outline only: not an eye, not a mark
    rim = s & ~ndi.binary_erosion(s, CROSS)
    okc = isdark if rimok is None else (isdark | rimok)
    fix = rim & ~okc[np.clip(L, 0, None)]
    L[fix] = dark
    return L, 0, int(fix.sum())


def neck_row(s):
    ys = np.where(s.any(1))[0]; top, bot = ys.min(), ys.max()
    cx = int(np.where(s[bot - 3:bot].any(0))[0].mean())
    def runw(y):
        r = s[y]
        if not r[cx]: return 10 ** 6
        l = cx
        while l > 0 and r[l - 1]: l -= 1
        rr = cx
        while rr < len(r) - 1 and r[rr + 1]: rr += 1
        return rr - l + 1
    hh = bot - top
    # every generated cat shares the base silhouette: the neck sits at rows 77-79 whatever it wears on its head
    return min(range(75, 82), key=lambda y: (runw(y), -y))


STEPS = (-2, -1, 0, 1, 2)


def seam(cost, y0, y1):
    c = cost[y0:y1].astype(np.float64); h, w = c.shape
    acc = np.zeros_like(c); bp = np.zeros((h, w), np.int8); acc[:, 0] = c[:, 0]
    for x in range(1, w):
        prev = acc[:, x - 1]
        cands = np.stack([np.roll(prev, s) + abs(s) * 0.02 for s in STEPS])
        for j, s in enumerate(STEPS):
            if s > 0: cands[j, :s] = 1e18
            if s < 0: cands[j, s:] = 1e18
        j = cands.argmin(0); acc[:, x] = c[:, x] + cands[j, np.arange(h)]; bp[:, x] = j
    y = int(acc[:, -1].argmin()); total = acc[y, -1]; path = np.zeros(w, int)
    for x in range(w - 1, -1, -1):
        path[x] = y + y0
        if x: y = y - STEPS[bp[y, x]]
    return path, float(total)


SHEETS = Path('/home/user/data/sheets')
D8 = [4, 1, 2, 5, 8, 7, 6, 3, 0]          # front, up, then clockwise
RGBF = np.array([[255, 0, 0], [0, 0, 255], [0, 170, 0], [0, 255, 0], [252, 0, 0], [0, 4, 244], [12, 180, 4]], np.float32)


def read_cells(i, pal, acols):
    a = np.asarray(Image.open(SHEETS / f'{i}.png').convert('RGBA'))
    n = a.shape[0] // 3
    out = []; rgbs = []
    for k in D8:
        cell = a[(k // 3) * n:(k // 3 + 1) * n, (k % 3) * n:(k % 3 + 1) * n]
        m = cell[..., 3] >= 128
        lab, nn = ndi.label(m)
        if nn > 1:
            sz = ndi.sum(m, lab, range(1, nn + 1)); m = np.isin(lab, np.where(np.asarray(sz) >= 0.012 * np.max(sz))[0] + 1)
        f = cell[..., :3].astype(np.float32)
        fr = (np.abs(f[:, :, None] - acols[None, None].astype(np.float32)).sum(-1).min(-1) < 120) & m & (f.max(-1) >= 70)
        d = np.abs(cell[..., :3].astype(np.int32)[:, :, None] - pal[None, None].astype(np.int32)).sum(-1)
        L = d.argmin(-1); L[~m] = len(pal)
        out.append((L, fr, m)); rgbs.append(cell[..., :3])
    return out, rgbs


def fit(lab, npal, T, r0, r1, c, org, R, step=1):
    """best box origin (px) so that the regridded labels match token labels T on rows r0:r1; R = radius in cells"""
    P = int(R * c) + 8
    lp = np.pad(lab, P, constant_values=npal)
    q = 4 * R
    gy = np.clip(((np.arange(-q, 400 + q) + .5) * c / 4 + org[1] + P).astype(int), 0, lp.shape[0] - 1)
    gx = np.clip(((np.arange(-q, 400 + q) + .5) * c / 4 + org[0] + P).astype(int), 0, lp.shape[1] - 1)
    L4 = lp[gy][:, gx]
    Tr = T[r0:r1]; tm = Tr >= 0
    best = (-1, 0, 0)
    for qy in range(-q, q + 1, step):
        rows = L4[q + qy + 2 + 4 * r0:q + qy + 2 + 4 * r1:4]
        for qx in range(-q, q + 1, step):
            S = rows[:, q + qx + 2:q + qx + 400:4]
            un = (S != npal) | tm
            v = ((S == Tr) & un).sum() / max(1, un.sum())
            if v > best[0]: best = (v, qx, qy)
    return best[0], (org[0] + best[1] * c / 4, org[1] + best[2] * c / 4)


def vote2(lab, fr, npal, c, org):
    P = 700; lp = np.pad(lab, P, constant_values=npal); fp = np.pad(fr, P)
    bx = (P + org[0], P + org[1], P + org[0] + 100 * c, P + org[1] + 100 * c)
    v = np.stack([np.asarray(Image.fromarray((lp == k).astype(np.float32)).resize((100, 100), Image.BOX, box=bx)) for k in range(npal + 1)], -1)
    F = np.asarray(Image.fromarray(fp.astype(np.float32)).resize((100, 100), Image.BOX, box=bx))
    L = v.argmax(-1); pur = v.max(-1); L[L == npal] = -1
    return L, pur, F


def build(i, G=100):
    t, solid, col, an, ok = token(i)
    ts = solid[..., 3] > 0
    pal = np.unique(solid[ts][:, :3], axis=0)
    if not (pal.max(-1) < 30).any(): pal = np.vstack([pal, [[0, 0, 0]]]).astype(np.uint8)
    npal = len(pal); dark = int(pal.astype(int).sum(-1).argmin()); isdark = pal.max(-1) < 70
    acols = np.array([hx(v)[:3] for v in col.values()])
    T100 = solid[1::2, 1::2]
    d = np.abs(T100[..., :3].astype(np.int32)[:, :, None] - pal[None, None].astype(np.int32)).sum(-1)
    TL = d.argmin(-1); TL[T100[..., 3] == 0] = -1
    ts100 = TL >= 0
    neck = neck_row(ts100)
    trim = ts100 & ~ndi.binary_erosion(ts100, CROSS)
    rimok = np.bincount(TL[trim], minlength=npal) >= 3
    tcount = np.bincount(TL[ts100], minlength=npal)
    tfl = np.array([min(np.abs(p.astype(int) - a.astype(int)).sum() for a in np.vstack([acols, RGBF])) < 150 for p in pal]) & ~isdark
    def specks(L):
        m = L >= 0
        same = np.zeros(L.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx: same |= (np.roll(np.roll(L, dy, 0), dx, 1) == L)
        return int((m & ~same).sum())
    isok = np.bincount(TL[iso_mask(TL)], minlength=npal) >= 2
    tspeck = specks(TL); tparts = int(ndi.label(ts100, SQ3)[1])
    tys = np.where(ts100.any(1))[0]; txs = np.where(ts100.any(0))[0]
    cells, cellrgb = read_cells(i, pal, acols)
    n = cells[0][0].shape[0]
    broken = float(cells[0][2].mean())
    def guess(m, c):
        ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
        return ((xs.min() + xs.max() + 1) / 2 - (txs.min() + txs.max() + 1) / 2 * c, ys.max() + 1 - (tys.max() + 2) * c)
    # front: scale + offset on head and neck
    L0f, fr0, m0 = cells[0]
    ys = np.where(m0.any(1))[0]
    c0 = (np.ptp(ys) + 1) / (np.ptp(tys) + 3)
    lab_nf = np.where(fr0, npal, L0f)
    r0, r1 = max(tys.min() - 2, 0), min(neck + 4, 100)
    best = None
    for sc in np.linspace(0.86, 1.14, 15):
        c = c0 * sc
        v, org = fit(lab_nf, npal, TL, r0, r1, c, guess(m0, c), 4, 2)
        if best is None or v > best[0]: best = (v, c, org)
    fitv, c, org0 = best
    frames = [with_aura(solid, col)]
    stats = []
    yy = np.arange(100)[:, None]
    for k in range(1, 9):
        Lk, frk, mk = cells[k]
        labk = np.where(frk, npal, Lk)
        bv, org = fit(labk, npal, TL, min(neck + 3, 94), 100, c, guess(mk, c), 5, 1)
        # GPT fringe = fringe-coloured pixels connected to the outside, at most 1.7 cells deep
        dout = ndi.distance_transform_cdt(mk, 'chessboard').astype(np.float32)
        fout = frk & (dout <= 2.4 * c)
        amb = fout & (tcount[np.clip(Lk, 0, npal - 1)] >= 8)          # the cat wears this colour too (antenna green vs green fringe)
        if amb.any():
            dk = mk & (cellrgb[k].max(-1) < 70)
            passable = ~mk | (dk & (dout <= c)) | frk
            pl, pn = ndi.label(passable)
            reached = pl == pl[0, 0]
            fout &= ~amb | ndi.binary_dilation(reached, SQ3)
        r = int(round(1.3 * c))
        mx = ndi.maximum_filter(np.where(fout, dout, 0), size=2 * r + 1)
        fout |= mk & ~fout & (dout <= 1.3 * c) & (mx > dout)          # the black line GPT draws outside its fringe
        labv = np.where(fout, npal, Lk)
        ph = lattice_phase(labv, c, org)
        L, pur, F = vote2(labv, frk & ~fout, npal, c, ph)
        peeled = int(fout.sum() / (c * c))
        s = L >= 0
        # slivers left outside the fringe: parts with no thickness
        dist = ndi.distance_transform_cdt(np.pad(s, 1), 'chessboard')[1:-1, 1:-1]
        cl, cn = ndi.label(s)
        if cn > 1:
            thick = ndi.maximum(dist, cl, range(1, cn + 1)); sz = ndi.sum(s, cl, range(1, cn + 1))
            keepc = np.where((np.asarray(thick) >= 2) & (np.asarray(sz) >= 0.012 * np.max(sz)))[0] + 1
            L[s & ~np.isin(cl, keepc)] = -1; s = L >= 0
        left = s & (F > .45) & ~isdark[np.clip(L, 0, None)]
        black = left & (dist <= 3) & (tcount[np.clip(L, 0, None)] < 8)
        L[black] = dark
        leak = int((left & ~black & (tcount[np.clip(L, 0, None)] < 8)).sum())
        L, _, rimfix = clean(L, pal, tfl & (tcount < 150), rimok, isok)
        cost = (L != TL).astype(float)
        path, sc = seam(cost, max(neck - 1, 0), min(98, neck + 7))
        above = yy < path[None, :]
        Lm = np.where(above, L, TL)
        Lm, _, r2 = clean(Lm, pal, tfl & (tcount < 150), rimok, isok)
        px = np.zeros((100, 100, 4), np.uint8)
        px[Lm >= 0, :3] = pal[Lm[Lm >= 0]]; px[Lm >= 0, 3] = 255
        px200 = np.kron(px, np.ones((2, 2, 1), np.uint8))
        keep = np.kron((Lm == TL) & ~above, np.ones((2, 2), bool))      # pinned body keeps the token's real pixels
        o = np.where(keep[..., None], solid, px200)
        frames.append(with_aura(o, col))
        hs = Lm >= 0
        cnt = np.bincount(Lm[hs], minlength=npal)
        miss = int(((tcount >= 12) & (cnt < 0.2 * tcount)).sum())
        stats.append({'seam': round(sc, 2), 'body': round(float(bv), 3), 'peeled': peeled, 'black': int(black.sum()), 'rimfix': rimfix + r2,
                      'lowpur': round(float((pur[above & (L >= 0)] < .55).mean()), 3), 'area': round(float(hs.sum() / ts100.sum()), 3),
                      'leak': max(leak, 0), 'miss': miss, 'specks': specks(Lm) - tspeck,
                      'top': int(np.where(hs.any(1))[0].min()) - int(tys.min()), 'parts': int(ndi.label(hs, SQ3)[1]) - tparts})
    return frames, {'id': i, 'cell': round(float(c), 3), 'aura': an, 'token_rule_ok': ok, 'front_agree': round(float(fitv), 4), 'neck': int(neck),
                    'sheet_fill': round(broken, 3), 'frames': stats}


def sheet(frames, bg, s=2):
    W = 200 * s
    im = Image.new('RGBA', (W * len(frames), W), bg)
    for k, f in enumerate(frames):
        im.alpha_composite(Image.fromarray(f, 'RGBA').resize((W, W), Image.NEAREST), (k * W, 0))
    return im


if __name__ == '__main__':
    for i in map(int, sys.argv[1:]):
        fr, st = build(i)
        print(st)
        sheet(fr, B[i]['bg'], 3).convert('RGB').save(f'/home/user/aud/v7_{i}.png')
