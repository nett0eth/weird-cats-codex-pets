# pet.py : Codex Pets drawn from the ORIGINAL site atlases (8 cols x 11 rows of 192x208, chromatic fringe baked in).
# Head follows an invisible cursor through the 16 look cells (rows 9-10), one neighbouring cell at a time, like the site.
import math, cv2, numpy as np
PETS = "/sessions/rcw-01wy4tnapeg5bpgsatps2crq/mnt/Claude Code/weirdcats-meme-gifs-promo/pets/"
CW, CH = 192, 208
LOOK = [(9, c) for c in range(8)] + [(10, c) for c in range(8)]      # clockwise from "up"
SAFE = list(range(2, 13))                                             # never the nape cells
FRONT = (0, 0)
HOP = [(4, c) for c in range(5)]; WAVE = [(3, c) for c in range(4)]; IDLE = [(0, c) for c in range(7)]
_atl, _anc, _big = {}, {}, {}
AURA = False   # True = keep the RGB aura fringe the site atlases bake around the outline
PINK = np.array([214, 59, 255], np.float32)                           # BGR of the site pink


def name(n):
    if n == "smoke" or n == 4: return "/home/user/wow/src/atlas04_nocigar.png"
    return "/home/user/wow/src/pets/weird-cats-%02d-laptop/spritesheet.webp" % n

def defringe(a, minpix=24, red_deep=6.5):
    """v2: strip the red/green/blue chromatic fringe the site atlases bake outside the black outline, and stray specks.
    Per cell: the cat = everything the black outline encloses (4-conn flood of the outside stops at the outline).
    Pixels outside it are kept only if they are a separate shape (the "!" / zzz emotes), not glued to the outline."""
    a = a.copy(); out_a = np.zeros_like(a)
    for r in range(a.shape[0] // CH):
        for c in range(a.shape[1] // CW):
            cl = a[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
            A = cl[..., 3] > 16
            if not A.any(): continue
            dark = A & (cl[..., :3].max(2) < 48)
            dark = cv2.dilate(dark.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0       # close 1-2 px gaps in the outline
            pad = np.pad(~dark, 1, constant_values=True).astype(np.uint8)
            nl, lab = cv2.connectedComponents(pad, connectivity=4)
            ext = (lab == lab[0, 0])[1:-1, 1:-1]
            body = A & ~ext
            lit = cl[..., :3].max(2) >= 48
            for _ in range(3):                                   # the closed outline swallowed 1 px of fringe: peel it back
                o = cv2.dilate((~body).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                rm = body & lit & o
                if not rm.any(): break
                body &= ~rm
            near = cv2.dilate(body.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            rest = A & ~body
            nl, lab, st, _ = cv2.connectedComponentsWithStats(rest.astype(np.uint8), 8)
            keep = body.copy()
            for i in range(1, nl):
                m = lab == i
                if st[i, cv2.CC_STAT_AREA] >= minpix and not (m & near).any(): keep |= m
            # where the outline has a gap (Beanie's hat in the run cells) the flood leaks: keep those pixels,
            # but peel the lit fringe off them from the outside, 4-connected, stopped by the black outline
            lk = rest & ~keep; lit = cl[..., :3].max(2) >= 48; cross = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
            for _ in range(5):
                o = cv2.dilate((~A).astype(np.uint8), cross) > 0
                rm = lk & lit & o
                if not rm.any(): break
                A = A & ~rm; lk &= ~rm
            keep |= lk
            nl, lab, st, _ = cv2.connectedComponentsWithStats(keep.astype(np.uint8), 8)
            for i in range(1, nl):
                if st[i, cv2.CC_STAT_AREA] < minpix: keep[lab == i] = False
            o = out_a[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]; o[keep] = cl[keep]; o[keep, 3] = 255
            # last fringe bits glued to an all-black body (Beanie): pure R/G/B pixels within 3 px of the outside become outline black
            dist = cv2.distanceTransform(keep.astype(np.uint8), cv2.DIST_L2, 3)
            q = o[..., :3].astype(np.int16); mx = q.max(2); md = np.sort(q, 2)[..., 1]
            am = q.argmax(2); pure = (mx >= 30) & (md <= 0.4 * mx)
            fr = keep & pure & (((am != 2) & (dist <= 6.5)) | ((am == 2) & (dist <= red_deep)))   # green/blue: no canon colour, go deeper; red: hat is near
            o[fr, :3] = 0
            # fringe trapped in black pockets (between body and tail): thin saturated lines walled by black on most sides
            for _ in range(3):
                q = o[..., :3].astype(np.int16); mx = q.max(2); mn = q.min(2)
                blk = (keep & (mx < 40)).astype(np.float32)
                nb = cv2.filter2D(blk, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - blk
                tr = keep & (mx >= 30) & (mx - mn > 0.5 * mx) & (nb >= 5)
                if not tr.any(): break
                o[tr, :3] = 0
            q = o[..., :3].astype(np.int16); mx = q.max(2); mn = q.min(2)
            sat = keep & (mx >= 30) & (mx - mn > 0.4 * mx); blk = keep & (mx < 40)
            nl, lab, st, _ = cv2.connectedComponentsWithStats(sat.astype(np.uint8), 8)
            for i in range(1, nl):
                if st[i, cv2.CC_STAT_AREA] > 30 or st[i, cv2.CC_STAT_TOP] < 100: continue     # top half = ears (Glitch's red earring is canon)
                m = lab == i; ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
                if (ring & blk).sum() >= 0.5 * ring.sum(): o[m, :3] = 0
    return out_a


def atlas(n):
    if n not in _atl:
        from PIL import Image
        raw = cv2.cvtColor(np.array(Image.open(name(n)).convert("RGBA")), cv2.COLOR_RGBA2BGRA)
        _atl[n] = raw if AURA else defringe(raw, red_deep=3.2 if n == 10 else 6.5)
        c = _atl[n][0:CH, 0:CW]; ys, xs = np.nonzero(c[..., 3] > 40); y1 = ys.max()
        band = ys >= y1 - 10
        _anc[n] = ((xs[band].min() + xs[band].max()) / 2.0, float(y1), float(ys.min()), float(xs.min()), float(xs.max()))
    return _atl[n]


def cell(n, rc):
    a = atlas(n); k = (n, rc)
    if k not in _big:
        r, c = rc; _big[k] = cv2.resize(a[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW], (CW * 6, CH * 6), interpolation=cv2.INTER_NEAREST)
    return _big[k]


SEQ = [LOOK[i] for i in range(3, 13)]        # right ... down/front ... left: the face-visible arc of the site's cursor ring
FI = 5                                       # LOOK[8] = looking at the camera


def look_script(seed, dur, rate=1.0, front=0.35):
    """events (t, target index in SEQ). A slow invisible cursor: side, front, other side..."""
    r = np.random.default_rng(seed); t = 0.0; ev = []; cur = FI
    while t < dur:
        tg = FI if r.random() < front else int(r.choice([0, 1, 2, 3, 7, 8, 9]))
        if tg == cur: tg = FI if cur != FI else int(r.choice([1, 2, 8, 9]))
        ev.append((t, tg)); cur = tg; t += float(r.uniform(0.7, 1.6)) / rate
    return ev


def look_cell(ev, t, step=1 / 13):
    """walk cell by cell toward the scripted target (smooth head turn, like the site following the mouse)."""
    pos = FI; tgt = FI; last = 0.0
    for (te, tg) in ev:
        if te > t: break
        n = int((te - last) / step); d = tgt - pos; pos += min(abs(d), n) * (1 if d > 0 else -1)
        tgt = tg; last = te
    n = int((t - last) / step); d = tgt - pos; pos += min(abs(d), n) * (1 if d > 0 else -1)
    return FRONT if int(pos) == FI and tgt == FI else SEQ[int(pos)]


def draw(img, n, rc, cx, feet, sc, hop=0.0, tint=None, glow=0.55, shadow=0.45, alpha=1.0, flip=False):
    """img BGR float32. (cx, feet) = paws point in px, sc = px per atlas px."""
    H, W = img.shape[:2]; atlas(n); ax, ay, top, xl, xr = _anc[n]
    cw = (xr - xl) * sc
    if glow > 0 or shadow > 0:      # floor: pink site glow + contact shadow (stay on the floor while the pet hops)
        rx, ry = 0.62 * cw, max(3.0, 0.11 * cw)
        X0, X1, Y0, Y1 = max(0, int(cx - rx * 2)), min(W, int(cx + rx * 2) + 1), max(0, int(feet - ry * 4)), min(H, int(feet + ry * 4) + 1)
        if X1 > X0 and Y1 > Y0:
            yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
            d = ((xx - cx) / rx) ** 2 + ((yy - feet) / ry) ** 2
            g = np.exp(-d * 1.1)[..., None] * glow * alpha
            s = np.exp(-(((xx - cx) / (rx * 0.62)) ** 2 + ((yy - feet) / (ry * 0.55)) ** 2) * 1.6)[..., None] * shadow * alpha * max(0.4, 1 - hop / (60 * sc + 1))
            reg = img[Y0:Y1, X0:X1]; reg[:] = reg * (1 - s); reg[:] = reg + (PINK - reg * 0.25) * g
    w, h = max(2, int(round(CW * sc))), max(2, int(round(CH * sc)))
    r, c = rc; a0 = atlas(n)                                   # v2: nearest straight from the atlas cell, whole-pixel placement (crisp, no blur)
    spr = cv2.resize(a0[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW], (w, h), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    if flip: spr = spr[:, ::-1]
    fx = cx - ax * sc; fy = feet - (ay + 1) * sc - hop
    ix, iy = int(round(fx)), int(round(fy))
    hh, ww = spr.shape[:2]
    X0, Y0, X1, Y1 = max(0, ix), max(0, iy), min(W, ix + ww), min(H, iy + hh)
    if X1 <= X0 or Y1 <= Y0: return
    s = spr[Y0 - iy:Y1 - iy, X0 - ix:X1 - ix]; a = s[..., 3:4] / 255.0 * alpha; rgb = s[..., :3]
    if tint is not None: rgb = rgb * tint
    reg = img[Y0:Y1, X0:X1]; reg[:] = reg * (1 - a) + rgb * a


def scene_tint(frame, cx, feet, sc, k=0.22):
    """mild colour of the room around the pet, so it sits in the light without losing canon colours."""
    H, W = frame.shape[:2]; r = int(140 * sc) + 20
    reg = frame[max(0, int(feet - r)):min(H, int(feet + r * 0.3)), max(0, int(cx - r)):min(W, int(cx + r))]
    if reg.size == 0: return None
    m = reg.reshape(-1, 3).mean(0); m = m / (m.max() + 1e-3)
    lum = float(reg.mean()) / 255
    return ((1 - k) + k * m) * float(np.clip(0.9 + 0.35 * lum, 0.9, 1.05))
