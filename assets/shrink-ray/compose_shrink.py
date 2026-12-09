# Weird Cats "SHRINK RAY" second mint price cut GIF (0.003 -> 0.0015 ETH).
# Glitch (09) zaps a giant ETH price coin with a shrink ray; Tux (05) reacts.
# Cats = canonical site atlas cells pasted 2x nearest, pixels untouched.
import math, sys, os
sys.argv = sys.argv[:1] + ['/tmp/_unused']
import base_hp as B
from base_hp import *
from PIL import Image, ImageDraw, ImageFilter
B.SHEETS['09'] = Image.open('/home/user/wc/packages/weird-cats-09-page-mascot/spritesheet.webp').convert('RGBA')

OUT = os.environ.get('OUT', '/home/user/res/shr')
os.makedirs(OUT, exist_ok=True)
N = 126
GOLD, GOLDD, GOLDL = (255, 200, 40), (190, 130, 20), (255, 236, 140)
GREEN = (120, 235, 150)

def coin(d_px, text, u):
    s = 4; r = d_px // s // 2
    im = Image.new('RGBA', (2 * r + 4, 2 * r + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = r + 2
    d.ellipse([c - r - 1, c - r - 1, c + r + 1, c + r + 1], fill=INK + (255,))
    d.ellipse([c - r, c - r, c + r, c + r], fill=GOLDD + (255,))
    d.ellipse([c - r, c - r, c + r - 2, c + r - 2], fill=GOLD + (255,))
    d.ellipse([c - r + 4, c - r + 4, c + r - 5, c + r - 5], outline=GOLDD + (255,))
    d.arc([c - r + 2, c - r + 2, c + r - 4, c + r - 4], 200, 260, fill=GOLDL + (255,), width=2)
    # little ETH diamond above the text
    dx, dy, h = c - 1, c - r // 2 - 2, max(3, r // 6)
    d.polygon([(dx, dy - h), (dx + h * 0.6, dy), (dx, dy + h), (dx - h * 0.6, dy)], fill=INK + (255,))
    im = im.resize((im.width * s, im.height * s), Image.NEAREST)
    t = text_img(text, u, INK)
    im.alpha_composite(t, ((im.width - t.width) // 2 - 4, (im.height - t.height) // 2 + u * 3))
    return im

BIG = coin(400, '0.003', 9)
SMALL = coin(260, '0.0015', 4)
CX, CY = 556, 560          # coin centre (stands on pedestal)

def gun():
    g = Image.new('RGBA', (40, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rectangle([0, 5, 22, 14], fill=INK + (255,)); d.rectangle([1, 6, 21, 13], fill=(70, 90, 130, 255))
    d.rectangle([1, 6, 21, 7], fill=(140, 170, 220, 255))
    for x in (6, 11, 16): d.rectangle([x, 6, x + 1, 13], fill=(200, 60, 60, 255))
    d.rectangle([4, 14, 10, 21], fill=INK + (255,)); d.rectangle([5, 14, 9, 20], fill=(50, 60, 90, 255))
    d.polygon([(22, 3), (30, 0), (30, 19), (22, 16)], fill=INK + (255,))
    d.polygon([(23, 4), (29, 2), (29, 17), (23, 15)], fill=(160, 200, 240, 255))
    d.rectangle([30, 7, 33, 12], fill=CYAN + (255,))
    return g.resize((g.width * 4, g.height * 4), Image.NEAREST)
GUN = gun()
GX, GY = 280, 640              # gun top-left
MUZ = (GX + 34 * 4, GY + 10 * 4)

T0 = caption('PRICE STILL TOO BIG?', 6)
T1 = caption('PRICE SHRUNK', 12, col=YEL)
SUB = caption('PUBLIC MINT NOW 0.0015 ETH', 4, col=WHITE, shadow=6)
AIRL = caption('PAID MORE? AIRDROP INCOMING', 4, col=YEL, shadow=6)
LIVE = caption('LIVE ON OPENSEA', 4, col=CYAN, shadow=6)
OOPS = caption('AGAIN.', 5, col=WHITE, shadow=6)

G_IDLE = [(0, 0), (0, 0), (0, 2), (0, 3), (0, 1), (0, 0), (0, 5), (0, 0)]
X_IDLE = [(0, 0), (0, 2), (0, 0), (0, 3), (0, 1), (0, 0), (0, 5), (0, 0)]
Z0, Z1 = 22, 46        # zap window
POP = 46

def pedestal(im):
    d = ImageDraw.Draw(im)
    x0, x1, y0 = CX - 120, CX + 120, 790
    d.rectangle([x0 - 4, y0 - 4, x1 + 4, 916], fill=INK)
    d.rectangle([x0, y0, x1, 912], fill=(44, 56, 86)); d.rectangle([x0, y0, x1, y0 + 12], fill=(80, 100, 140))
    d.rectangle([x1 - 16, y0 + 12, x1, 912], fill=(32, 40, 64))

def frame(t):
    im = big(base()); pedestal(im)
    shake = (0, 0)
    if POP <= t < POP + 6: shake = ((-1) ** t * (12 - 2 * (t - POP)), ((-1) ** (t // 2)) * 6)
    # coin
    if t < Z0:
        c = BIG; bob = int(math.sin(t * 0.4) * 4)
    elif t < POP:
        k = (t - Z0) / (POP - Z0)
        pulse = 1 + 0.06 * math.sin(t * 2.2)
        f = (1 - 0.5 * k ** 1.6) * pulse
        c = BIG.resize((int(BIG.width * f), int(BIG.height * f)), Image.NEAREST)
        bob = ((-1) ** t) * 4
    else:
        k = t - POP
        sc = 1 + 0.35 * math.exp(-k * 0.35) * math.cos(k * 0.9)
        c = SMALL if k > 12 else SMALL.resize((int(SMALL.width * sc), int(SMALL.height * sc)), Image.NEAREST)
        bob = int(math.sin(t * 0.4) * 3)
    base_y = 790                     # coin sits on pedestal top
    im.alpha_composite(c, (CX - c.width // 2 + shake[0], base_y - c.height + 6 + bob + shake[1]))
    # beam
    if Z0 <= t < POP:
        top = base_y - c.height // 2 + bob
        bm = Image.new('RGBA', (W, W), (0, 0, 0, 0)); bd = ImageDraw.Draw(bm)
        pts = []
        n = 9
        for i in range(n + 1):
            x = MUZ[0] + (CX - c.width // 2 + 10 - MUZ[0]) * i / n
            y = MUZ[1] + (top - MUZ[1]) * i / n + (0 if i in (0, n) else ((-1) ** (i + t)) * 14)
            pts.append((x, y))
        bd.line(pts, fill=CYAN + (255,), width=26)
        g = bm.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(g); im.alpha_composite(g)
        bm2 = Image.new('RGBA', (W, W), (0, 0, 0, 0)); ImageDraw.Draw(bm2).line(pts, fill=WHITE + (255,), width=8)
        im.alpha_composite(bm2)
        # sparkle rings around coin
        rd = ImageDraw.Draw(im)
        rr = c.width // 2 + 18 + (t % 4) * 10
        rd.ellipse([CX - rr, top - rr, CX + rr, top + rr], outline=CYAN + (255,), width=6)
    if POP <= t < POP + 2:
        im = Image.blend(im, Image.new('RGBA', (W, W), (255, 255, 255, 255)), 0.5 if t == POP else 0.22)
    # charge glow on gun
    # cats
    gx, gy = 0, 540
    xx, xy = 690, 540
    if t < 14:
        gc = cell('09', *G_IDLE[(t // 2) % 8]); xc = cell('05', *X_IDLE[(t // 2) % 8])
    elif t < POP:
        gc = cell('09', 2, 5) if t < Z0 else cell('09', *[(2, 5), (2, 4)][(t // 2) % 2])
        xc = cell('05', 4, 1)
        gx += ((-1) ** t) * 3 if t >= Z0 else 0
    else:
        ph = (t - POP) // 3
        gc = cell('09', *[(7, 2), (7, 1), (3, 2), (7, 4)][ph % 4])
        xc = cell('05', *[(3, 1), (3, 2), (3, 0), (3, 2)][ph % 4])
        hop = (t - POP) % 6
        gy -= [0, 10, 16, 10, 0, 0][hop]; xy -= [0, 0, 10, 16, 10, 0][hop]
    im.alpha_composite(gc, (gx + shake[0] // 2, gy))
    im.alpha_composite(xc.transpose(Image.FLIP_LEFT_RIGHT), (xx + shake[0] // 2, xy))
    # gun in front of Glitch until the pop, then dropped on the floor
    if t < POP:
        rec = 6 if Z0 <= t < POP and t % 2 else 0
        gy2 = GY + (0 if t >= 10 else 40 - t * 4)
        im.alpha_composite(GUN, (GX - rec, gy2))
        if 14 <= t < Z0:
            gl = Image.new('RGBA', (W, W), (0, 0, 0, 0))
            r = 8 + (t - 14) * 4
            ImageDraw.Draw(gl).ellipse([MUZ[0] - r, MUZ[1] - r, MUZ[0] + r, MUZ[1] + r], fill=CYAN + (255,))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6)))
    else:
        im.alpha_composite(GUN.rotate(-8, expand=True, resample=Image.NEAREST), (GX + 40, 880))
    # titles
    if 4 <= t < POP:
        im.alpha_composite(T0, ((W - T0.width) // 2, 186))
    if 30 <= t < POP:
        im.alpha_composite(OOPS, (790, 470))
    if t >= POP + 1:
        k = t - POP - 1
        sc = 1.0 + 0.25 * math.exp(-k * 0.7) if k < 8 else 1.0
        ti = T1 if sc == 1.0 else T1.resize((int(T1.width * sc), int(T1.height * sc)), Image.NEAREST)
        im.alpha_composite(ti, ((W - ti.width) // 2 + shake[0], 168 - ti.height // 2 + shake[1]))
    if t >= POP + 8:
        im.alpha_composite(SUB, ((W - SUB.width) // 2, 236))
    if t >= POP + 14:
        im.alpha_composite(LIVE, ((W - LIVE.width) // 2, 966))
    if t >= 78:
        k = t - 78; sc = 1.0 + 0.3 * math.exp(-k * 0.8)
        A = AIRL if k > 10 else AIRL.resize((int(AIRL.width * sc), int(AIRL.height * sc)), Image.NEAREST)
        im.alpha_composite(A, ((W - A.width) // 2, 300 - (A.height - AIRL.height) // 2))
    im.alpha_composite(LOGOM, (28, 28))
    if t >= N - 5:
        im = Image.blend(im, Image.new('RGBA', (W, W), (12, 13, 15, 255)), (t - (N - 6)) / 5)
    if t < 3:
        im = Image.blend(Image.new('RGBA', (W, W), (12, 13, 15, 255)), im, (t + 1) / 3)
    return im.convert('RGB')

for t in range(N):
    frame(t).save(f'{OUT}/f{t:03d}.png')
print('done')
