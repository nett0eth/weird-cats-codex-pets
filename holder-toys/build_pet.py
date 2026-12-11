"""Build a Codex Pet v2 package (pet.json + spritesheet.webp) for one revealed Weird Cat.

Source: the token's 9-frame head-turn strip (0 front, 1 up, 2 up-right, 3 right,
4 down-right, 5 down, 6 down-left, 7 left, 8 up-left). Atlas 1536x2288, 8x11 cells
of 192x208, same row layout as the site's laptop pets.
Usage: python build_pet.py STRIP.png TOKEN_ID OUTDIR
"""
import io, json, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

CW, CH, COLS, ROWS = 192, 208, 8, 11
FLOOR = 200          # feet line inside the cell

# ---------- tiny pixel FX, drawn in blocks of B px ----------
B = 3
def glyph(rows, pal):
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w * B, h * B), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal:
                for dy in range(B):
                    for dx in range(B):
                        px[x * B + dx, y * B + dy] = pal[ch]
    return im

INK = (12, 13, 15, 255); PAPER = (240, 238, 228, 255)
BUB = (28, 32, 44, 255); EDGE = (150, 210, 230, 255)
def bubble(inner, color):
    base = ["  .........  ",
            " .#########. ",
            ".###########.",
            ".###########.",
            ".###########.",
            ".###########.",
            ".###########.",
            " .#########. ",
            "  ...##....  ",
            "     #.      ",
            "     .       "]
    im = glyph(base, {'.': EDGE, '#': BUB})
    g = glyph(inner, {'x': color})
    im.alpha_composite(g, ((im.width - g.width) // 2, 2 * B))
    return im

BANG = ["x", "x", "x", " ", "x"]
QUEST = ["xxx", "  x", " xx", "   ", " x "]
CHECK = ["    x", "   x ", "x x  ", " x   ", "     "][:4] + [" "*5]
FX = {
    'bang': bubble(BANG, (255, 92, 92, 255)),
    'quest': bubble(QUEST, (255, 214, 64, 255)),
    'check': bubble(CHECK, (110, 230, 120, 255)),
}
SPARK = glyph([" y ", "yyy", " y "], {'y': (255, 220, 70, 255)})

def laptop(w):
    """Open laptop seen from behind (lid faces us, screen faces the cat)."""
    bw = max(16, w // B)
    rows = [" " + "." * (bw - 2) + " "]
    for _ in range(13):
        rows.append("." + "#" * (bw - 2) + ".")
    rows.append("." * bw)
    rows.append(".." + "=" * (bw - 4) + "..")
    rows.append(" " + "." * (bw - 2) + " ")
    im = glyph(rows, {'.': (20, 24, 30, 255), '#': (54, 66, 84, 255), '=': (120, 140, 160, 255)})
    # logo dot (cyan glow from the lid)
    logo = glyph(["cc", "cc"], {'c': (80, 230, 240, 255)})
    im.alpha_composite(logo, (im.width // 2 - B, 5 * B))
    return im

# ---------- source frames ----------
def load_frames(strip_path):
    s = Image.open(strip_path).convert('RGBA')
    fw = s.width // 9
    frames = [s.crop((i * fw, 0, (i + 1) * fw, s.height)) for i in range(9)]
    # hard alpha (canon strips are soft): keep crisp edges
    out = []
    for f in frames:
        a = np.array(f)
        a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
        out.append(Image.fromarray(a))
    return out

def half(frames):
    """NFT strips are 1 px = 1 art px, but the art is mostly drawn in 2x2 blocks (the token's 8-px cells).
    Fold to that 2x grid (best phase, tie -> darker) so the pet gets the same chunky pixel size as the
    original District pets instead of fine detail that turns to mush when the map draws it small."""
    arrs = [np.array(f) for f in frames]
    best = None
    for py in (0, 1):
        for px in (0, 1):
            miss = 0
            for a in arrs[:1]:
                b = a[py:py + (a.shape[0] - py) // 2 * 2, px:px + (a.shape[1] - px) // 2 * 2]
                q = b.reshape(b.shape[0] // 2, 2, b.shape[1] // 2, 2, 4)
                miss += int((q != q[:, :1, :, :1]).any(-1).sum())
            if best is None or miss < best[0]: best = (miss, py, px)
    _, py, px = best
    out = []
    for a in arrs:
        b = a[py:py + (a.shape[0] - py) // 2 * 2, px:px + (a.shape[1] - px) // 2 * 2]
        H, W = b.shape[0] // 2, b.shape[1] // 2
        q = b.reshape(H, 2, W, 2, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, 4, 4)
        res = np.zeros((H, W, 4), np.uint8)
        for y in range(H):
            for x in range(W):
                px4 = [tuple(int(t) for t in v) for v in q[y, x] if v[3] > 0]
                if len(px4) < 2: continue
                cnt = {}
                for v in px4: cnt[v] = cnt.get(v, 0) + 1
                res[y, x] = max(cnt, key=lambda v: (cnt[v], -sum(v[:3])))
        out.append(Image.fromarray(res))
    return out

def prep(frames):
    frames = half(frames) if frames[0].width <= 260 else frames
    boxes = [f.getbbox() for f in frames]
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes); y1 = max(b[3] for b in boxes)
    w, h = x1 - x0, y1 - y0
    s = min(180 / w, 200 / h)
    if frames[0].width <= 130:            # folded NFT strip: whole-number scale keeps every pixel square
        s = int(s) if s >= 2 else s        # very tall hats: keep the size, accept uneven rows
    out = []
    for f in frames:
        c = f.crop((x0, y0, x1, y1))
        out.append(c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.NEAREST))
    cx = (boxes[0][0] + boxes[0][2]) / 2 - x0
    return out, cx * s

def cell(src, cx, dy=0, dx=0, fx=None, fxpos=None, extra=None):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    x = round(CW / 2 - cx) + dx
    y = FLOOR - src.height + dy
    layer = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); layer.paste(src, (x, y), src); im.alpha_composite(layer)
    if extra:
        for e, pos in extra:
            im.alpha_composite(e, pos)
    if fx is not None:
        top = max(2, y - 4)
        p = fxpos or (min(CW - fx.width - 2, round(CW / 2 + 18)), max(0, top - fx.height + 30))
        im.alpha_composite(fx, p)
    return im

def build(strip_path):
    raw = load_frames(strip_path)
    F, cx = prep(raw)
    atlas = Image.new('RGBA', (CW * COLS, CH * ROWS), (0, 0, 0, 0))
    def put(r, c, im): atlas.alpha_composite(im, (c * CW, r * CH))
    head_top = min(FLOOR - f.height for f in F)
    fxp = lambda fx: (min(CW - fx.width - 2, CW // 2 + 22), max(0, head_top - 8))

    # 0 idle (7): calm look around, last col = plain front (site uses col 6 as rest)
    for c, (k, d) in enumerate([(0, 0), (0, 1), (8, 0), (0, 1), (2, 0), (0, 1), (0, 0)]):
        put(0, c, cell(F[k], cx, dy=d))
    # 1 run right (8) / 2 run left (8): hop + head leads the way
    hop = [0, -4, -8, -4, 0, -4, -8, -4]
    for c in range(8):
        put(1, c, cell(F[3 if c % 4 < 2 else 4], cx, dy=hop[c], dx=(c % 2) * 2))
        put(2, c, cell(F[7 if c % 4 < 2 else 6], cx, dy=hop[c], dx=-(c % 2) * 2))
    # 3 waving (4): looks at you, little bounce
    for c, (k, d) in enumerate([(0, 0), (2, -3), (0, -5), (8, -3)]):
        put(3, c, cell(F[k], cx, dy=d))
    # 4 jumping (5)
    up = min(22, max(6, head_top - 2))
    for c, (k, d) in enumerate([(0, 2), (1, -up // 2), (1, -up), (0, -up // 2), (0, 0)]):
        ex = [(SPARK, (CW // 2 - 50, 150)), (SPARK, (CW // 2 + 40, 140))] if c == 2 else None
        put(4, c, cell(F[k], cx, dy=d, extra=ex))
    # 5 failed (8): "!" bubble, head drops
    for c in range(8):
        k = [0, 5, 5, 6, 5, 4, 5, 0][c]
        put(5, c, cell(F[k], cx, dy=[0, 1, 1, 1, 1, 1, 1, 0][c], fx=FX['bang'], fxpos=fxp(FX['bang'])))
    # 6 waiting (6): "?" bubble, looks around
    for c, k in enumerate([0, 8, 1, 2, 0, 0]):
        put(6, c, cell(F[k], cx, fx=FX['quest'], fxpos=fxp(FX['quest'])))
    # 7 running = working (6): laptop, head down / typing bob
    lt = laptop(int(F[0].width * 0.8))
    lpos = (CW // 2 - lt.width // 2 - 10, FLOOR - lt.height + 6)
    for c, (k, d) in enumerate([(5, 0), (5, 1), (4, 0), (5, 1), (6, 0), (0, 0)]):
        put(7, c, cell(F[k], cx, dy=d, extra=[(lt, lpos)]))
    # 8 review (6): check bubble
    for c, k in enumerate([0, 4, 5, 4, 0, 0]):
        put(8, c, cell(F[k], cx, fx=FX['check'], fxpos=fxp(FX['check'])))
    # 9/10 look: 16 directions clockwise from up; odd ones snap to a neighbour
    for d in range(16):
        k = 1 + ((d // 2) if d % 2 == 0 else ((d + (1 if d % 4 == 1 else -1)) // 2) % 8) % 8
        put(9 + d // 8, d % 8, cell(F[k], cx))
    return atlas

def package(strip_path, token_id, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    atlas = build(strip_path)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', lossless=True, method=6)
    pid = f'weird-cats-nft-{token_id}'
    manifest = {"id": pid, "displayName": f"Weird Cat #{token_id}",
                "description": f"Your Weird Cat #{token_id} as a Codex Pet. Looks back at your cursor.",
                "spritesheetPath": "spritesheet.webp", "spriteVersionNumber": 2, "kind": "animal"}
    (outdir / f'{pid}.webp').write_bytes(buf.getvalue())
    with zipfile.ZipFile(outdir / f'{pid}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pet.json', json.dumps(manifest, indent=2) + '\n')
        z.writestr('spritesheet.webp', buf.getvalue())
    return atlas

if __name__ == '__main__':
    package(sys.argv[1], sys.argv[2], sys.argv[3])
