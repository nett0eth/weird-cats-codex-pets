# Weird Cats "HALF PRICE" mint price cut GIF.
# Scene drawn in code at 256 px and scaled 4x nearest; cats = canonical site atlas cells
# (Beanie 10, Glitch 09) pasted 2x nearest, pixels untouched.
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import font

W, L, FPS = 1024, 256, 12
VAR = os.environ.get('VAR', '1')
N = 90 if VAR == '1' else 114
REPO = '/home/user/repo/packages'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
LOGO = Image.open('/mnt/user-data/uploads/Claude Code/weirdcats-31m-giphy/a/weird-cats-logo-2026.png').convert('RGBA')
SHEETS = {p: Image.open(f'{REPO}/weird-cats-{p}-page-mascot/spritesheet.webp').convert('RGBA') for p in ('09', '10')}

def cell(p, r, c, s=2):
    cl = SHEETS[p].crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))
    a = np.asarray(cl).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    cl = Image.fromarray(a)
    return cl.resize((cl.width * s, cl.height * s), Image.NEAREST)

# ---------- palette (navy / charcoal, no purple) ----------
WALL, WALL2, WALL3 = (16, 22, 40), (20, 28, 50), (12, 17, 31)
FLOOR, FLOOR2 = (10, 12, 18), (16, 19, 28)
INK = (10, 10, 14)
PAPER, PAPERD = (242, 234, 214), (196, 186, 160)
YEL, YELD = (255, 212, 0), (205, 160, 0)
WHITE = (255, 255, 255)
CYAN = (120, 225, 255)
FLOOR_Y = 228

def base():
    im = Image.new('RGB', (L, L), WALL); d = ImageDraw.Draw(im)
    for y in range(0, FLOOR_Y, 12):            # pixel brick wall
        off = 0 if (y // 12) % 2 == 0 else 12
        d.line([(0, y), (L, y)], fill=WALL3)
        for x in range(-off, L, 24): d.line([(x, y), (x, y + 11)], fill=WALL3)
    for y in range(0, FLOOR_Y, 12):
        d.line([(0, y + 1), (L, y + 1)], fill=WALL2)
    d.rectangle([0, FLOOR_Y, L, L], fill=FLOOR)
    for y in range(FLOOR_Y + 5, L, 8): d.line([(0, y), (L, y)], fill=FLOOR2)
    d.rectangle([0, FLOOR_Y - 2, L, FLOOR_Y - 1], fill=(30, 40, 66))
    return im

def big(im): return im.resize((W, W), Image.NEAREST).convert('RGBA')

def text_img(t, u, col):
    m = font.mask(t, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)

def caption(text, u, outline=3, col=WHITE, shadow=10):
    """title style: thin black outline + soft shadow, no box"""
    m = font.mask(text, u); pad = outline + shadow + 6
    b = np.pad(m, pad)
    out = ndi.binary_dilation(b, np.ones((2 * outline + 1, 2 * outline + 1), bool))
    h, w = b.shape
    sh = np.zeros((h, w), np.uint8); sh[out] = 200
    sh = Image.fromarray(sh).filter(ImageFilter.GaussianBlur(shadow * 0.6))
    sh = np.roll(np.asarray(sh), (5, 4), (0, 1))
    a = np.zeros((h, w, 4), np.uint8); a[..., 3] = sh
    a[out] = (0, 0, 0, 255); a[b] = col + (255,)
    return Image.fromarray(a)

def logo_mark(w=230):
    lg = LOGO.crop(LOGO.getchannel('A').getbbox())
    return lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
LOGOM = logo_mark()

# ---------- price tags (hi-res RGBA) ----------
def tag(wd, ht, text, u, fill, edge, tcol, hole=True):
    s = 4; lw, lh = wd // s, ht // s
    im = Image.new('RGBA', (lw + 2, lh + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, lw, lh], radius=3, fill=INK + (255,))
    d.rounded_rectangle([2, 2, lw - 1, lh - 1], radius=2, fill=fill + (255,))
    d.line([(3, lh - 2), (lw - 2, lh - 2)], fill=edge + (255,))
    d.line([(lw - 2, 3), (lw - 2, lh - 2)], fill=edge + (255,))
    if hole:
        cx = lw // 2; d.ellipse([cx - 3, 4, cx + 3, 10], fill=edge + (255,)); d.ellipse([cx - 1, 6, cx + 1, 8], fill=INK + (255,))
    im = im.resize(((lw + 2) * s, (lh + 2) * s), Image.NEAREST)
    t = text_img(text, u, tcol)
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2 + (16 if hole else 0)))
    return im

OLD = tag(580, 228, '0.006 ETH', 10, PAPER, PAPERD, INK)
NEW = tag(360, 160, '0.003 ETH', 6, YEL, YELD, INK)
TAGX, TAGY = (W - OLD.width) // 2, 318            # old tag hangs here
NEWX, NEWY = (W - NEW.width) // 2, 340
HOOK = (W // 2, 282)

TITLE0 = caption('TOO EXPENSIVE?', 8)
TITLE = caption('HALF PRICE', 13, col=YEL)
SUB = caption('MINT PRICE CUT IN HALF', 5, col=WHITE, shadow=6)
SUB2 = caption('PUBLIC MINT ON OPENSEA', 4, col=CYAN, shadow=6)
AIR1 = caption('MINTED AT 0.006?', 5, col=WHITE, shadow=6)
AIR2 = caption('AIRDROP INCOMING', 5, col=YEL, shadow=6)

def rot(im, ang):
    return im.rotate(ang, resample=Image.NEAREST, expand=True)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

# ---------- cats ----------
B_IDLE = [(0, 0), (0, 0), (0, 1), (0, 0), (0, 0), (0, 2), (0, 3), (0, 0)]
G_IDLE = [(0, 0), (0, 0), (0, 2), (0, 3), (0, 1), (0, 0), (0, 5), (0, 0)]
def cats(t):
    """returns list of (img, x, y)"""
    bx, by = 20, 540
    gx, gy = 620, 540
    if t < 14:
        b = cell('10', *B_IDLE[(t // 2) % 8]); g = cell('09', *G_IDLE[(t // 2) % 8])
    elif t < 22:
        b = cell('10', 4, 1); g = cell('09', 4, 1)              # "!" shocked at the price
    elif t < 34:                                               # Beanie leaps and swipes
        b = cell('10', 7, 3) if t < 28 else cell('10', 2, 5)
        k = (t - 22) / 12; by = 540 - math.sin(k * math.pi) * 230; bx = 20 + math.sin(min(1, k * 2) * math.pi / 2) * 130
        g = cell('09', 4, 1)
    else:                                                      # celebration loop
        ph = (t - 34) // 3
        b = cell('10', *[(3, 1), (3, 2), (7, 1), (3, 0)][ph % 4])
        g = cell('09', *[(7, 2), (7, 1), (3, 2), (7, 4)][ph % 4])
        hop = (t - 34) % 6
        by -= [0, 10, 16, 10, 0, 0][hop]; gy -= [0, 0, 10, 16, 10, 0][hop]
    return [(b, int(bx), int(by)), (g.transpose(Image.FLIP_LEFT_RIGHT), gx, gy)]

# ---------- frame ----------
CUT = 26   # frame of the slash
def frame(t):
    im = big(base())
    d = ImageDraw.Draw(im)
    shake = (0, 0)
    if CUT <= t < CUT + 6: shake = ((-1) ** t * (12 - 2 * (t - CUT)), ((-1) ** (t // 2)) * 6)
    sway = math.sin(t * 0.35) * 3 if t < CUT else 0
    # string + hook
    d.rectangle([HOOK[0] - 10, HOOK[1] - 8, HOOK[0] + 10, HOOK[1]], fill=(70, 80, 100))
    if t < CUT + 1:
        d.line([HOOK, (W // 2, TAGY + 30)], fill=(200, 200, 200), width=4)
        tg = rot(OLD, sway)
        im.alpha_composite(tg, (TAGX - (tg.width - OLD.width) // 2 + shake[0], TAGY - (tg.height - OLD.height) // 2 + shake[1]))
    else:
        # new small tag drops in on the string, bouncing
        k = t - CUT - 1
        sc = min(1, k / 3) * (1 + 0.25 * math.sin(min(k, 9) / 9 * math.pi * 2) * math.exp(-k * 0.15)) if k < 9 else 1.0
        sc = max(sc, 0.05)
        ny = NEWY
        d.line([HOOK, (W // 2, ny + 30)], fill=(200, 200, 200), width=4)
        nt = NEW if sc == 1.0 else NEW.resize((max(1, int(NEW.width * sc)), max(1, int(NEW.height * sc))), Image.NEAREST)
        tg = rot(nt, math.sin(k * 0.6) * 6 * math.exp(-k * 0.12))

        im.alpha_composite(tg, ((W - tg.width) // 2 + shake[0], NEWY + NEW.height // 2 - tg.height // 2 + shake[1]))
        # halves of the old tag fall away
        if k < 13:
            hw = OLD.width // 2
            for side in (0, 1):
                half = OLD.crop((side * hw, 0, (side + 1) * hw, OLD.height))
                ang = (12 + k * 4) * (1 if side == 0 else -1)
                hh = rot(half, ang)
                x = TAGX + side * hw + (-1 if side == 0 else 1) * k * 14 - (hh.width - half.width) // 2
                y = TAGY + int(k * k * 4.6) - (hh.height - half.height) // 2
                im.alpha_composite(hh, (x + shake[0], y + shake[1]))
    # claw slash
    if CUT - 2 <= t < CUT + 4:
        prog = min(1, (t - CUT + 3) / 3)
        sl = Image.new('RGBA', (W, W), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for i in range(3):
            x0, y0 = 300 + i * 120, 290; x1, y1 = 420 + i * 120, 640
            xe, ye = x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog
            sd.line([(x0, y0), (xe, ye)], fill=CYAN + (255,), width=30)
        glow = sl.filter(ImageFilter.GaussianBlur(14))
        im.alpha_composite(glow); im.alpha_composite(glow)
        sl2 = Image.new('RGBA', (W, W), (0, 0, 0, 0)); sd2 = ImageDraw.Draw(sl2)
        for i in range(3):
            x0, y0 = 300 + i * 120, 290; x1, y1 = 420 + i * 120, 640
            sd2.line([(x0, y0), (x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog)], fill=WHITE + (255,), width=14)
        im.alpha_composite(sl2)
    if CUT <= t < CUT + 2:   # white flash
        im = Image.blend(im, Image.new('RGBA', (W, W), (255, 255, 255, 255)), 0.45 if t == CUT else 0.2)
    # cats
    for c, x, y in cats(t):
        im.alpha_composite(c, (x + shake[0] // 2, y))
    # titles
    if 8 <= t < CUT:
        im.alpha_composite(TITLE0, ((W - TITLE0.width) // 2, 180))
    if t >= CUT + 1:
        k = t - CUT - 1
        sc = 1.0 + 0.25 * math.exp(-k * 0.7) if k < 8 else 1.0
        ti = TITLE if sc == 1.0 else TITLE.resize((int(TITLE.width * sc), int(TITLE.height * sc)), Image.NEAREST)
        im.alpha_composite(ti, ((W - ti.width) // 2 + shake[0], 170 - ti.height // 2 + shake[1]))
    if t >= CUT + 8:
        im.alpha_composite(SUB, ((W - SUB.width) // 2, 232))
    if VAR == '1' and t >= CUT + 14:
        im.alpha_composite(SUB2, ((W - SUB2.width) // 2, 950))
    if VAR == '2' and CUT + 14 <= t < 60:
        im.alpha_composite(SUB2, ((W - SUB2.width) // 2, 950))
    if VAR == '2' and t >= 60:
        k = t - 60; sc = 1.0 + 0.3 * math.exp(-k * 0.8)
        for i, A in enumerate((AIR1, AIR2)):
            if k < i * 6: continue
            a = A if k > 10 + i * 6 else A.resize((int(A.width * sc), int(A.height * sc)), Image.NEAREST)
            im.alpha_composite(a, ((W - a.width) // 2, 902 + i * 52 - (a.height - A.height) // 2))
    im.alpha_composite(LOGOM, (28, 28))
    # loop fade
    if t >= N - 5:
        im = Image.blend(im, Image.new('RGBA', (W, W), (12, 13, 15, 255)), (t - (N - 6)) / 5)
    if t < 3:
        im = Image.blend(Image.new('RGBA', (W, W), (12, 13, 15, 255)), im, (t + 1) / 3)
    return im.convert('RGB')

if __name__ == '__main__':
  for t in range(N):
    frame(t).save(f'{OUT}/f{t:03d}.png')
print('done')
