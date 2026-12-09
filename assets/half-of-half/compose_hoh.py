# Weird Cats "HALF OF HALF" second mint price cut GIF (0.003 -> 0.0015 ETH).
# Reuses the HALF PRICE scene kit (base_hp.py = compose.py helpers). Cats = canonical site
# atlas cells (Beanie 10, Tux 05) pasted 2x nearest, pixels untouched.
import math, sys, os
sys.argv = sys.argv[:1] + ['/tmp/_unused']
from base_hp import *
from PIL import Image, ImageDraw, ImageFilter

OUT = os.environ.get('OUT', '/home/user/res/hoh')
os.makedirs(OUT, exist_ok=True)
N = 120
GREEN, GREEND = (120, 235, 150), (70, 170, 100)

CUR = tag(500, 200, '0.003 ETH', 8, YEL, YELD, INK)        # last week's tag, now the victim
NEWT = tag(300, 136, '0.0015 ETH', 4, GREEN, GREEND, INK)  # half of half
TAGY = 318
NEWY = 344
HOOK = (W // 2, 282)

T_AGAIN = caption('STILL TOO EXPENSIVE?', 6)
T_HALF = caption('HALF OF HALF', 12, col=YEL)
SUB = caption('PUBLIC MINT NOW 0.0015 ETH', 4, col=WHITE, shadow=6)
LIVE = caption('LIVE ON OPENSEA', 4, col=CYAN, shadow=6)
AIR1 = caption('PAID MORE?', 5, col=WHITE, shadow=6)
AIR2 = caption('AIRDROP INCOMING', 5, col=YEL, shadow=6)
AIRL = caption('PAID MORE? AIRDROP INCOMING', 4, col=YEL, shadow=6)
HUH = caption('...AGAIN?', 5, col=WHITE, shadow=6)

B_IDLE = [(0, 0), (0, 0), (0, 1), (0, 0), (0, 0), (0, 2), (0, 3), (0, 0)]
X_IDLE = [(0, 0), (0, 2), (0, 0), (0, 3), (0, 1), (0, 0), (0, 5), (0, 0)]
CUT = 34

def cats(t):
    bx, by = 600, 540          # Beanie on the right this time
    xx, xy = 24, 540           # Tux (05) on the left
    if t < 20:
        b = cell('10', *B_IDLE[(t // 2) % 8]); x = cell('05', *X_IDLE[(t // 2) % 8])
    elif t < 26:
        b = cell('10', 4, 1); x = cell('05', 4, 1)
    elif t < 40:               # Beanie leaps right-to-left and swipes
        b = cell('10', 7, 3) if t < 34 else cell('10', 2, 5)
        k = (t - 26) / 14
        by = 540 - math.sin(k * math.pi) * 240
        bx = 600 - math.sin(min(1, k * 2) * math.pi / 2) * 150
        x = cell('05', 4, 1)
        b = b.transpose(Image.FLIP_LEFT_RIGHT)
        return [(x, xx, xy), (b, int(bx), int(by))]
    else:
        ph = (t - 40) // 3
        b = cell('10', *[(3, 1), (3, 2), (7, 1), (3, 0)][ph % 4])
        x = cell('05', *[(7, 2), (7, 1), (3, 2), (7, 4)][ph % 4])
        hop = (t - 40) % 6
        by -= [0, 10, 16, 10, 0, 0][hop]; xy -= [0, 0, 10, 16, 10, 0][hop]
    return [(x, xx, xy), (b.transpose(Image.FLIP_LEFT_RIGHT), bx, by)]

def slash(im, prog, flip):
    for layer, col, wd, blur in ((0, CYAN, 30, 14), (1, WHITE, 14, 0)):
        sl = Image.new('RGBA', (W, W), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for i in range(3):
            x0, y0 = 300 + i * 120, 290; x1, y1 = 420 + i * 120, 640
            if flip: x0, x1 = W - x0, W - x1
            sd.line([(x0, y0), (x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog)], fill=col + (255,), width=wd)
        if blur:
            g = sl.filter(ImageFilter.GaussianBlur(blur)); im.alpha_composite(g); im.alpha_composite(g)
        else:
            im.alpha_composite(sl)

def frame(t):
    im = big(base()); d = ImageDraw.Draw(im)
    shake = (0, 0)
    if CUT <= t < CUT + 6: shake = ((-1) ** t * (12 - 2 * (t - CUT)), ((-1) ** (t // 2)) * 6)
    d.rectangle([HOOK[0] - 10, HOOK[1] - 8, HOOK[0] + 10, HOOK[1]], fill=(70, 80, 100))
    tx = (W - CUR.width) // 2
    if t < CUT + 1:
        sway = math.sin(t * 0.35) * 3
        d.line([HOOK, (W // 2, TAGY + 30)], fill=(200, 200, 200), width=4)
        tg = rot(CUR, sway)
        im.alpha_composite(tg, (tx - (tg.width - CUR.width) // 2 + shake[0], TAGY - (tg.height - CUR.height) // 2 + shake[1]))
    else:
        k = t - CUT - 1
        sc = min(1, k / 3) * (1 + 0.3 * math.sin(min(k, 9) / 9 * math.pi * 2) * math.exp(-k * 0.15)) if k < 9 else 1.0
        sc = max(sc, 0.05)
        d.line([HOOK, (W // 2, NEWY + 30)], fill=(200, 200, 200), width=4)
        nt = NEWT if sc == 1.0 else NEWT.resize((max(1, int(NEWT.width * sc)), max(1, int(NEWT.height * sc))), Image.NEAREST)
        tg = rot(nt, math.sin(k * 0.6) * 8 * math.exp(-k * 0.12))
        im.alpha_composite(tg, ((W - tg.width) // 2 + shake[0], NEWY + NEWT.height // 2 - tg.height // 2 + shake[1]))
        if k < 13:
            hw = CUR.width // 2
            for side in (0, 1):
                half = CUR.crop((side * hw, 0, (side + 1) * hw, CUR.height))
                ang = (14 + k * 5) * (1 if side == 0 else -1)
                hh = rot(half, ang)
                x = tx + side * hw + (-1 if side == 0 else 1) * k * 15 - (hh.width - half.width) // 2
                y = TAGY + int(k * k * 4.6) - (hh.height - half.height) // 2
                im.alpha_composite(hh, (x + shake[0], y + shake[1]))
    if CUT - 2 <= t < CUT + 4:
        slash(im, min(1, (t - CUT + 3) / 3), True)
    if CUT <= t < CUT + 2:
        im = Image.blend(im, Image.new('RGBA', (W, W), (255, 255, 255, 255)), 0.45 if t == CUT else 0.2)
    for c, x, y in cats(t):
        im.alpha_composite(c, (x + shake[0] // 2, int(y)))
    # Tux deadpan line before the cut
    if 22 <= t < CUT - 2:
        im.alpha_composite(HUH, (60, 500))
    if 6 <= t < CUT:
        im.alpha_composite(T_AGAIN, ((W - T_AGAIN.width) // 2, 186))
    if t >= CUT + 1:
        k = t - CUT - 1
        sc = 1.0 + 0.25 * math.exp(-k * 0.7) if k < 8 else 1.0
        ti = T_HALF if sc == 1.0 else T_HALF.resize((int(T_HALF.width * sc), int(T_HALF.height * sc)), Image.NEAREST)
        im.alpha_composite(ti, ((W - ti.width) // 2 + shake[0], 168 - ti.height // 2 + shake[1]))
    if t >= CUT + 8:
        im.alpha_composite(SUB, ((W - SUB.width) // 2, 236))
    if t >= CUT + 14:
        im.alpha_composite(LIVE, ((W - LIVE.width) // 2, 966))
    if t >= 70:
        k = t - 70; sc = 1.0 + 0.3 * math.exp(-k * 0.8)
        A = AIRL if k > 10 else AIRL.resize((int(AIRL.width * sc), int(AIRL.height * sc)), Image.NEAREST)
        im.alpha_composite(A, ((W - A.width) // 2, 500 - (A.height - AIRL.height) // 2))
    im.alpha_composite(LOGOM, (28, 28))
    if t >= N - 5:
        im = Image.blend(im, Image.new('RGBA', (W, W), (12, 13, 15, 255)), (t - (N - 6)) / 5)
    if t < 3:
        im = Image.blend(Image.new('RGBA', (W, W), (12, 13, 15, 255)), im, (t + 1) / 3)
    return im.convert('RGB')

for t in range(N):
    frame(t).save(f'{OUT}/f{t:03d}.png')
print('done')
