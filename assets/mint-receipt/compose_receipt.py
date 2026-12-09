# Weird Cats "CHEAPER THAN YOUR COFFEE" mint quote GIF (public mint 0.0015 ETH).
# Cashier (15) rings up a mystery cat box for customer (22); receipt prints long.
# Cats = canonical site atlas cells pasted 2x nearest, pixels untouched.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import font

W, L = 1024, 256
N = 138
RES = '/home/user/res'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/out/receipt'
os.makedirs(OUT, exist_ok=True)
SHEETS = {p: Image.open(f'{RES}/weird-cats-{p}-laptop.webp').convert('RGBA') for p in ('15', '22')}
def cell(p, r, c, s=2):
    cl = SHEETS[p].crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))
    a = np.asarray(cl).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    cl = Image.fromarray(a)
    return cl.resize((cl.width * s, cl.height * s), Image.NEAREST)

WALL, WALL2, WALL3 = (16, 22, 40), (20, 28, 50), (12, 17, 31)
FLOOR, FLOOR2 = (10, 12, 18), (16, 19, 28)
INK = (10, 10, 14)
PAPER, PAPERD = (244, 238, 222), (200, 190, 166)
YEL = (255, 212, 0); WHITE = (255, 255, 255); CYAN = (120, 225, 255)
RED = (255, 70, 70); GREEN = (120, 235, 150)
FLOOR_Y = 228

def base():
    im = Image.new('RGB', (L, L), WALL); d = ImageDraw.Draw(im)
    for y in range(0, FLOOR_Y, 12):
        off = 0 if (y // 12) % 2 == 0 else 12
        d.line([(0, y), (L, y)], fill=WALL3)
        for x in range(-off, L, 24): d.line([(x, y), (x, y + 11)], fill=WALL3)
        d.line([(0, y + 1), (L, y + 1)], fill=WALL2)
    d.rectangle([0, FLOOR_Y, L, L], fill=FLOOR)
    for y in range(FLOOR_Y + 5, L, 8): d.line([(0, y), (L, y)], fill=FLOOR2)
    d.rectangle([0, FLOOR_Y - 2, L, FLOOR_Y - 1], fill=(30, 40, 66))
    # shop sign "OPEN" neon on the wall (cyan)
    return im

def text_img(t, u, col):
    m = font.mask(t, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)

def caption(text, u, outline=3, col=WHITE, shadow=10):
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

lg = Image.open(f'{RES}/weird-cats-logo-2026.png').convert('RGBA')
lg = lg.crop(lg.getchannel('A').getbbox()); LOGOM = lg.resize((230, round(lg.height * 230 / lg.width)), Image.LANCZOS)

# ---------- layout ----------
CTOP = 640                    # counter top surface y
CX0, CX1 = 400, 1024
CASH_X, CASH_Y = 600, 262     # cashier sprite (384x416), laptop bottom ~ counter top
CUST_X, CUST_Y = 6, 500
BOX_X, BOX_Y = 430, CTOP - 112
RX0, RW = 440, 392            # receipt
SLOT_Y = CTOP + 36

def counter(im):
    d = ImageDraw.Draw(im)
    d.rectangle([CX0 - 4, CTOP - 4, CX1, 916], fill=INK)
    d.rectangle([CX0, CTOP, CX1, CTOP + 20], fill=(86, 104, 146))       # top surface
    d.rectangle([CX0, CTOP + 20, CX1, 912], fill=(40, 52, 82))          # front panel
    d.rectangle([CX0, CTOP + 20, CX1, CTOP + 28], fill=(28, 36, 60))
    for y in (CTOP + 120, CTOP + 128):
        d.rectangle([CX0, y, CX1, y + 4], fill=YEL if y == CTOP + 120 else (180, 140, 0))
    # receipt slot
    d.rectangle([RX0 - 14, SLOT_Y - 10, RX0 + RW + 14, SLOT_Y + 4], fill=INK)
    d.rectangle([RX0 - 10, SLOT_Y - 6, RX0 + RW + 10, SLOT_Y], fill=(16, 20, 32))

def box_img():
    s = 4; b = Image.new('RGBA', (30, 28), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.polygon([(2, 8), (7, 1), (11, 7), (18, 7), (22, 1), (27, 8)], fill=INK + (255,))   # cat ears
    d.rectangle([1, 7, 28, 27], fill=INK + (255,))
    d.rectangle([2, 8, 27, 26], fill=(196, 140, 72, 255))
    d.rectangle([2, 8, 27, 10], fill=(226, 172, 100, 255))
    d.polygon([(4, 7), (7, 3), (10, 7)], fill=(196, 140, 72, 255)); d.polygon([(19, 7), (22, 3), (25, 7)], fill=(196, 140, 72, 255))
    d.rectangle([24, 11, 27, 26], fill=(160, 110, 52, 255))
    d.rectangle([13, 8, 16, 26], fill=(230, 220, 190, 255))  # tape
    b = b.resize((b.width * s, b.height * s), Image.NEAREST)
    q = text_img('?', 7, INK); b.alpha_composite(q, ((b.width - q.width) // 2 - 6, 52))
    return b
BOX = box_img()

LINES = [('WEIRD CATS MART', None, 'c'), ('-' * 20, None, 'c'),
         ('1X WEIRD CAT', '0.0015', 'l'), ('HEAD TURN', 'FREE', 'l'), ('FOLLOWS CURSOR', 'FREE', 'l'), ('ATTITUDE', 'FREE', 'l'),
         ('-' * 20, None, 'c'), ('TOTAL', '0.0015 ETH', 'l'), ('NO REGRETS', None, 'c')]
U = 3; LH = 30; RTOP_PAD = 22
FULL_H = RTOP_PAD + len(LINES) * LH + 20

def receipt(h):
    """receipt paper, first h px visible (paper scrolls out of the slot: newest line at top)"""
    im = Image.new('RGBA', (RW, FULL_H), PAPER + (255,)); d = ImageDraw.Draw(im)
    for i, (a, b, al) in enumerate(LINES):
        y = RTOP_PAD + i * LH
        ta = text_img(a, U, INK) if a else None
        if ta is not None:
            x = (RW - ta.width) // 2 if al == 'c' else 22
            im.alpha_composite(ta, (x, y))
        if b:
            col = (200, 30, 30) if b != 'FREE' else (20, 130, 60)
            if a == 'TOTAL': col = INK
            tb = text_img(b, U, col); im.alpha_composite(tb, (RW - 22 - tb.width, y))
    d.rectangle([RW - 6, 0, RW - 1, FULL_H], fill=PAPERD + (255,))
    # zigzag torn bottom
    for x in range(0, RW, 16):
        d.polygon([(x, FULL_H), (x + 8, FULL_H - 8), (x + 16, FULL_H)], fill=(0, 0, 0, 0))
    h = max(0, min(FULL_H, int(h)))
    # paper exits slot: show the bottom-most h px of the printed strip at top (printed order top->down)
    return im.crop((0, 0, RW, h)) if h else None

T_ASK = caption('ONE WEIRD CAT, PLEASE', 6)
T_BEEP = caption('BEEP!', 7, col=RED, shadow=6)
T_HUH = caption('...THAT\'S IT?', 5, col=WHITE, shadow=6)
T1 = caption('CHEAPER THAN', 9, col=YEL)
T2 = caption('YOUR COFFEE', 9, col=YEL)
SUB = caption('PUBLIC MINT 0.0015 ETH', 4, col=WHITE, shadow=6)
LIVE = caption('LIVE ON OPENSEA', 4, col=CYAN, shadow=6)

SCAN0, SCAN1 = 24, 38
P0, P1 = 40, 86          # printing window
PUNCH = 92

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def frame(t):
    im = base().resize((W, W), Image.NEAREST).convert('RGBA')
    shake = (0, 0)
    if PUNCH <= t < PUNCH + 6: shake = ((-1) ** t * (12 - 2 * (t - PUNCH)), ((-1) ** (t // 2)) * 6)
    # cashier (behind counter)
    if t < PUNCH:
        cc = cell('15', 7, (t // 2) % 6)
    else:
        cc = cell('15', 8, ((t - PUNCH) // 3) % 6)
    dy = 0 if t < PUNCH else 56
    im.alpha_composite(cc, (CASH_X + shake[0] // 2, CASH_Y + dy + shake[1] // 2))
    counter(im)
    # mystery box slides onto counter
    if t < 20:
        bx = int(BOX_X - (1 - ease(t / 14)) * 260); by = BOX_Y - int(abs(math.sin(min(t, 14) / 14 * math.pi)) * 40)
    else:
        bx, by = BOX_X, BOX_Y
        if t >= PUNCH: by -= [0, 14, 22, 14, 0, 0][(t - PUNCH) % 6]
    im.alpha_composite(BOX, (bx + shake[0], by + shake[1]))
    # scanner beam
    if SCAN0 <= t < SCAN1:
        k = (t - SCAN0) / (SCAN1 - SCAN0)
        sy = BOX_Y + 10 + int((BOX.height - 20) * (0.5 - 0.5 * math.cos(k * math.pi * 2)))
        bm = Image.new('RGBA', (W, W), (0, 0, 0, 0)); bd = ImageDraw.Draw(bm)
        bd.line([(bx - 20, sy), (bx + BOX.width + 20, sy)], fill=RED + (255,), width=10)
        g = bm.filter(ImageFilter.GaussianBlur(8)); im.alpha_composite(g); im.alpha_composite(g)
        ImageDraw.Draw(im).line([(bx - 20, sy), (bx + BOX.width + 20, sy)], fill=(255, 220, 220), width=3)
    if SCAN1 - 2 <= t < SCAN1 + 8:
        im.alpha_composite(T_BEEP, (bx + 10, BOX_Y - 90))
    if SCAN1 - 1 <= t < SCAN1 + 1:
        im = Image.blend(im, Image.new('RGBA', (W, W), (255, 90, 90, 255)), 0.18)
    # receipt
    if t >= P0:
        k = min(1, (t - P0) / (P1 - P0))
        h = FULL_H * k
        r = receipt(h)
        if r is not None:
            jit = ((-1) ** t) * 2 if t < P1 else 0
            # printed strip hangs from the slot; the newest line is at the slot
            im.alpha_composite(r, (RX0 + jit + shake[0], SLOT_Y + shake[1]) if False else (RX0 + jit + shake[0], SLOT_Y + int(FULL_H - h) * 0 + shake[1]))
    # customer
    if t < SCAN1 + 6:
        cu = cell('22', 0, [0, 0, 2, 0, 4, 5, 6, 0][(t // 3) % 8])
    elif t < PUNCH:
        cu = cell('22', 5, ((t - SCAN1) // 3) % 8)
    else:
        cu = cell('22', 8, ((t - PUNCH) // 3) % 6)
    hop = [0, 10, 16, 10, 0, 0][(t - PUNCH) % 6] if t >= PUNCH else 0
    im.alpha_composite(cu, (CUST_X + shake[0] // 2, CUST_Y - hop))
    # titles
    if 4 <= t < SCAN1 - 2:
        im.alpha_composite(T_ASK, ((W - T_ASK.width) // 2, 170))
    if 64 <= t < PUNCH:
        im.alpha_composite(T_HUH, (40, 420))
    if t >= PUNCH:
        k = t - PUNCH
        sc = 1.0 + 0.25 * math.exp(-k * 0.7) if k < 8 else 1.0
        for T, y in ((T1, 150), (T2, 236)):
            ti = T if sc == 1.0 else T.resize((int(T.width * sc), int(T.height * sc)), Image.NEAREST)
            im.alpha_composite(ti, ((W - ti.width) // 2 + shake[0], y - ti.height // 2 + shake[1]))
    if t >= PUNCH + 8:
        im.alpha_composite(SUB, ((W - SUB.width) // 2, 300))
    if t >= PUNCH + 14:
        im.alpha_composite(LIVE, (14, 950))
    im.alpha_composite(LOGOM, (28, 28))
    if t >= N - 5:
        im = Image.blend(im, Image.new('RGBA', (W, W), (12, 13, 15, 255)), (t - (N - 6)) / 5)
    if t < 3:
        im = Image.blend(Image.new('RGBA', (W, W), (12, 13, 15, 255)), im, (t + 1) / 3)
    return im.convert('RGB')

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    rng = [int(x) for x in only.split(',')] if only else range(N)
    for t in rng: frame(t).save(f'{OUT}/f{t:03d}.png')
    print('done', FULL_H)
