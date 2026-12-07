# Option 3: split-flap price board 0.006 -> 0.003, then an airdrop crate parachutes in for 0.006 minters.
import math, sys, os
os.environ['VAR'] = '2'
from compose import *

OUT3 = sys.argv[1] if len(sys.argv) > 1 else 'out3'
os.makedirs(OUT3, exist_ok=True)
N3 = 114
FLIPS = [16, 20, 24]            # 6->5, 5->4, 4->3
DONE = 27
TITLE_A = caption('MINT PRICE', 10)
CELL_W, CELL_H, GAP = 104, 156, 10
CHARS = ['0', '.', '0', '0']
BX = 132; BY = 300
PANEL = (BX - 26, BY - 26, BX + 5 * (CELL_W + GAP) - GAP + 26 + 200, BY + CELL_H + 26)

def digit_at(t):
    v = 6
    for f in FLIPS:
        if t >= f + 2: v -= 1
    return str(v)

def draw_cell(im, x, ch, flip=None, hot=False):
    c = Image.new('RGBA', (CELL_W, CELL_H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, CELL_W - 1, CELL_H - 1], radius=10, fill=(26, 30, 38, 255), outline=(0, 0, 0, 255), width=4)
    d.rectangle([4, 4, CELL_W - 5, CELL_H // 2], fill=(32, 37, 47, 255))
    col = YEL if hot else WHITE
    g = text_img(ch, 16, col)
    c.alpha_composite(g, ((CELL_W - g.width) // 2, (CELL_H - g.height) // 2))
    if flip is not None:            # flap halfway: squash the top half
        top = c.crop((0, 0, CELL_W, CELL_H // 2))
        sq = max(2, int(CELL_H // 2 * flip))
        c.paste((26, 30, 38, 255), (4, 4, CELL_W - 4, CELL_H // 2))
        c.alpha_composite(top.resize((CELL_W, sq), Image.NEAREST), (0, CELL_H // 2 - sq))
    d = ImageDraw.Draw(c); d.line([(4, CELL_H // 2), (CELL_W - 5, CELL_H // 2)], fill=(0, 0, 0, 255), width=4)
    im.alpha_composite(c, (x, BY))

def crate():
    s = 4; lw, lh = 52, 38
    c = Image.new('RGBA', (lw, lh), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, lw - 1, lh - 1], fill=INK + (255,))
    d.rectangle([1, 1, lw - 2, lh - 2], fill=(150, 98, 52, 255))
    for y in (1, lh - 5): d.rectangle([1, y, lw - 2, y + 3], fill=(112, 70, 36, 255))
    d.line([(2, 2), (lw - 3, lh - 3)], fill=(112, 70, 36, 255), width=2)
    c = c.resize((lw * s, lh * s), Image.NEAREST)
    lab = caption('AIRDROP', 4, col=YEL, shadow=2, outline=3)
    c.alpha_composite(lab, ((c.width - lab.width) // 2, (c.height - lab.height) // 2))
    return c
CRATE = crate()

def chute(open_k):
    w = int(300 * open_k); h = int(120 * open_k)
    c = Image.new('RGBA', (320, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    if w < 10: return c
    cx = 160; x0, x1 = cx - w // 2, cx + w // 2
    d.pieslice([x0, 10, x1, 10 + 2 * h], 180, 360, fill=INK + (255,))
    d.pieslice([x0 + 5, 15, x1 - 5, 10 + 2 * h], 180, 360, fill=WHITE + (255,))
    for i in range(1, 6, 2):    # yellow stripes
        a0, a1 = 180 + i * 30, 180 + (i + 1) * 30
        d.pieslice([x0 + 5, 15, x1 - 5, 10 + 2 * h], a0, a1, fill=YEL + (255,))
    for xx in (x0 + 10, cx, x1 - 10):
        d.line([(xx, 10 + h), (cx + (xx - cx) // 3, 258)], fill=(220, 220, 220, 255), width=3)
    return c

def cats3(t):
    gx, gy = 20, 540; bx, by = 620, 540
    if t < FLIPS[0]:
        g = cell('09', *G_IDLE[(t // 2) % 8]); b = cell('10', *B_IDLE[(t // 2) % 8])
    elif t < DONE:
        g = cell('09', 4, 1); b = cell('10', 4, 1)
        if any(f <= t < f + 2 for f in FLIPS): gy -= 14; by -= 14
    elif t < 44:
        g = cell('09', *[(7, 1), (7, 4)][(t // 3) % 2]); b = cell('10', *[(3, 1), (7, 1)][(t // 3) % 2])
    elif t < 58:
        g = cell('09', 4, 1); b = cell('10', 4, 1)      # look up: what is falling?
    else:
        ph = (t - 58) // 3
        g = cell('09', *[(7, 2), (3, 2), (7, 5), (3, 0)][ph % 4]); b = cell('10', *[(3, 2), (7, 2), (3, 3), (7, 5)][ph % 4])
        hop = (t - 58) % 6
        gy -= [0, 10, 16, 10, 0, 0][hop]; by -= [0, 0, 10, 16, 10, 0][hop]
    return [(g, gx, gy), (b.transpose(Image.FLIP_LEFT_RIGHT), bx, by)]

LAND = 58
def frame3(t):
    im = big(base()); d = ImageDraw.Draw(im)
    shake = (0, 0)
    if DONE <= t < DONE + 5: shake = ((-1) ** t * (10 - 2 * (t - DONE)), 0)
    if LAND <= t < LAND + 4: shake = (0, (-1) ** t * (10 - 2 * (t - LAND)))
    ox, oy = shake
    # board
    pnl = Image.new('RGBA', (W, W), (0, 0, 0, 0)); pd = ImageDraw.Draw(pnl)
    p = [PANEL[0] + ox, PANEL[1] + oy, PANEL[2] + ox, PANEL[3] + oy]
    pd.rounded_rectangle(p, radius=18, fill=(8, 9, 12, 255), outline=(60, 70, 92, 255), width=5)
    for bx in (p[0] + 14, p[2] - 22):
        pd.ellipse([bx, p[1] + 12, bx + 8, p[1] + 20], fill=(60, 70, 92, 255))
    im.alpha_composite(pnl)
    for i, ch in enumerate(CHARS):
        draw_cell(im, BX + i * (CELL_W + GAP) + ox, ch)
    flip = None
    for f in FLIPS:
        if f <= t < f + 2: flip = 0.5 if t == f else 0.15
    hot = t >= DONE
    draw_cell(im, BX + 4 * (CELL_W + GAP) + ox, digit_at(t), flip, hot)
    eth = text_img('ETH', 10, YEL if hot else WHITE)
    im.alpha_composite(eth, (BX + 5 * (CELL_W + GAP) + 10 + ox, BY + (CELL_H - eth.height) // 2 + oy))
    if DONE <= t < DONE + 2:
        im = Image.blend(im, Image.new('RGBA', (W, W), (255, 255, 255, 255)), 0.4 if t == DONE else 0.18)
    # crate + parachute
    if 40 <= t:
        if t < LAND:
            k = (t - 40) / (LAND - 40)
            cy = int(-260 + (900 - CRATE.height + 260) * (k ** 1.15)); sway = int(math.sin(t * 0.5) * 18 * (1 - k))
            op = min(1, (t - 40) / 3)
        else:
            cy = 900 - CRATE.height - int(max(0, 26 * math.sin((t - LAND) * 1.1) * math.exp(-(t - LAND) * 0.35))); sway = 0
            op = max(0, 1 - (t - LAND) / 5)
        cx = (W - CRATE.width) // 2 + sway
        if op > 0:
            ch = chute(op)
            im.alpha_composite(ch, (cx + CRATE.width // 2 - 160, cy - 250 + int((1 - op) * 120)))
        im.alpha_composite(CRATE, (cx + ox, cy + oy))
    for c, x, y in cats3(t):
        im.alpha_composite(c, (x + ox // 2, y))
    # titles
    if t < DONE:
        if t >= 4: im.alpha_composite(TITLE_A, ((W - TITLE_A.width) // 2, 170 - TITLE_A.height // 2))
    else:
        k = t - DONE; sc = 1.0 + 0.25 * math.exp(-k * 0.7) if k < 8 else 1.0
        ti = TITLE if sc == 1.0 else TITLE.resize((int(TITLE.width * sc), int(TITLE.height * sc)), Image.NEAREST)
        im.alpha_composite(ti, ((W - ti.width) // 2 + ox, 170 - ti.height // 2 + oy))
    if t >= LAND + 2:
        k = t - LAND - 2; sc = 1.0 + 0.3 * math.exp(-k * 0.8)
        for i, A in enumerate((AIR1, AIR2)):
            if k < i * 6: continue
            a = A if k > 10 + i * 6 else A.resize((int(A.width * sc), int(A.height * sc)), Image.NEAREST)
            im.alpha_composite(a, ((W - a.width) // 2, 902 + i * 52 - (a.height - A.height) // 2))
    im.alpha_composite(LOGOM, (28, 28))
    if t >= N3 - 5:
        im = Image.blend(im, Image.new('RGBA', (W, W), (12, 13, 15, 255)), (t - (N3 - 6)) / 5)
    if t < 3:
        im = Image.blend(Image.new('RGBA', (W, W), (12, 13, 15, 255)), im, (t + 1) / 3)
    return im.convert('RGB')

for t in range(N3):
    frame3(t).save(f'{OUT3}/f{t:03d}.png')
print('done3')
