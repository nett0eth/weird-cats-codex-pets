"""Batch 27: life after the reveal (holders, mint at 0.0015). Every GIF has its own scene, framing and cat.
Same engine as batch 26 (original 9-direction head sheets, laptop pet atlas, caption_v3 glyphs, logo top-left)."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from engine import *
from pieces import ease, path, sprite, plain, hop, HEART, STAR, BANG
from pieces2 import paste_atlas, paste_cat_k, head_k, lg, stars, atlas

C.G['@'] = ['.####.', '##..##', '##.###', '##.###', '##.##.', '##....', '.#####']
FPS = 15
SPARK = ["...X...", "...W...", "X.WWW.X", ".WWWWW.", "X.WWW.X", "...W...", "...X..."]
CHECK = ["......XX", ".....XGX", "X...XGX.", "XX.XGX..", "XGXGX...", ".XGX....", "..X....."]


def finish(fr, cap, cur=None, pressed=False, shake=(0, 0)):
    if cur is not None:
        fr.alpha_composite(CUR_P if pressed else CUR, (int(cur[0]) // 2 * 2, int(cur[1]) // 2 * 2))
    if shake != (0, 0):
        b = Image.new('RGBA', fr.size, (0, 0, 0, 255)); b.alpha_composite(fr, (int(shake[0]), int(shake[1]))); fr = b
    fr = caption(fr, cap)
    watermark(fr)
    return fr


def cell_k(pid, d, k, flip=False):
    key = (pid, d, k, flip)
    if key not in SHEETS:
        c = cell(pid, d, 1)
        if k != 1: c = c.resize((round(400 * k), round(400 * k)), Image.NEAREST)
        if flip: c = c.transpose(Image.FLIP_LEFT_RIGHT)
        SHEETS[key] = c
    return SHEETS[key]


def paste_k(fr, pid, d, px, py, k, flip=False):
    c = cell_k(pid, d, k, flip)
    ax = (400 - ANCH[0]) if flip else ANCH[0]
    fr.alpha_composite(c, (int(round(px - ax * k)), int(round(py - ANCH[1] * k))))


_GLOW = {}
def glow(fr, pid, d, px, py, k, col, r=14, flip=False):
    key = (pid, d, k, flip, r)
    if key not in _GLOW:
        a = np.array(cell_k(pid, d, k, flip))[..., 3] > 0
        g = ndi.binary_dilation(a, iterations=r)
        _GLOW[key] = Image.fromarray((g * 255).astype('uint8'))
    m = _GLOW[key]
    ax = (400 - ANCH[0]) if flip else ANCH[0]
    lay = Image.new('RGBA', m.size, col + (255,))
    fr.paste(lay, (int(round(px - ax * k)), int(round(py - ANCH[1] * k))), m)


def sparkle(fr, x, y, s=6):
    sprite(fr, SPARK, int(x) // s * s, int(y) // s * s, s)


def blink_dir(t, seq):
    """seq = [(t_start, d), ...] -> direction at t"""
    d = seq[0][1]
    for t0, dd in seq:
        if t >= t0: d = dd
    return d


# ------------------------------------------------------------------ 01 STAGE REVEAL (wc0305)
STAGE = None
def stage_bg():
    im = lg(col=(10, 12, 20)); d = ImageDraw.Draw(im)
    for y in range(0, 190, 6):
        for x in range((y // 6) % 2 * 3, L, 6): d.point((x, y), fill=(16, 18, 28))
    d.rectangle((0, 190, L, L), fill=BLACK)
    for i, y in enumerate(range(191, L, 6)):
        d.rectangle((0, y, L, y + 5), fill=(92, 58, 34) if i % 2 else (106, 68, 40))
    # side drapes (fixed)
    for x0, x1 in ((0, 26), (230, L)):
        d.rectangle((x0, 0, x1, 192), fill=(120, 14, 24))
        for x in range(x0 + 3, x1, 6): d.line((x, 0, x, 192), fill=(86, 8, 16))
    d.rectangle((0, 0, L, 14), fill=(120, 14, 24)); d.rectangle((0, 14, L, 16), fill=(220, 170, 60))
    for x in range(4, L, 10): d.rectangle((x, 16, x + 4, 20), fill=(220, 170, 60))
    return im


def p01(t, T=5.4):
    global STAGE
    if STAGE is None: STAGE = stage_bg()
    im = STAGE.copy(); d = ImageDraw.Draw(im)
    fr = up(im)
    # spotlight
    on = t > 1.4
    if on:
        a = int(70 * min(1, (t - 1.4) / 0.3))
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(440, 0), (584, 0), (800, 900), (224, 900)], fill=(255, 240, 180, a // 2))
        ld.ellipse((240, 840, 784, 960), fill=(255, 240, 180, a))
        fr.alpha_composite(lay)
    px, py, k = 512, 905, 1.55
    seq = [(0, 7), (1.9, 3), (2.4, 5), (2.9, 1), (3.3, 4)]
    dd = blink_dir(t, seq)
    lift = hop(t, 3.3, 0.3, 30)
    paste_k(fr, 'wc0305', dd, px, py - lift, k)
    if t > 3.5:
        for j in range(5):
            ph = (t * 0.9 + j / 5) % 1
            a = j * 1.3
            sparkle(fr, 512 + math.cos(a) * (260 + 40 * ph), 560 + math.sin(a) * 260 - 120 * ph, 6)
    # main curtain rises 0.5 -> 1.6
    rise = ease((t - 0.5) / 1.1)
    bottom = int(192 * 4 * (1 - rise))
    if bottom > 0:
        cur = Image.new('RGBA', (1024, bottom + 40), (0, 0, 0, 0)); cd = ImageDraw.Draw(cur)
        cd.rectangle((0, 0, 1024, bottom), fill=(140, 18, 28))
        for x in range(0, 1024, 48):
            cd.rectangle((x + 30, 0, x + 47, bottom), fill=(100, 10, 20))
            cd.rectangle((x + 4, 0, x + 12, bottom), fill=(176, 34, 40))
        for x in range(0, 1024, 48):
            cd.rectangle((x, bottom, x + 40, bottom + 16), fill=(140, 18, 28))
            cd.rectangle((x, bottom + 16, x + 40, bottom + 24), fill=(220, 170, 60))
        fr.alpha_composite(cur, (0, 0))
    return finish(fr, 'I WAS ALWAYS THIS WEIRD')


# ------------------------------------------------------------------ 02 NEW PFP (Lucky + phone)
PHONE2 = None
def phone2_bg():
    im = lg(col=(18, 44, 58)); d = ImageDraw.Draw(im)
    for y in range(0, L, 8):
        for x in range((y // 8) % 2 * 4, L, 8): d.point((x, y), fill=(24, 54, 70))
    d.rectangle((0, 214, L, L), fill=BLACK); d.rectangle((0, 215, L, L), fill=(60, 40, 30)); d.rectangle((0, 215, L, 218), fill=(90, 62, 44))
    # phone
    X0, Y0, X1, Y1 = 136, 22, 240, 212
    d.rectangle((X0 - 2, Y0 - 2, X1 + 2, Y1 + 2), fill=BLACK)
    d.rectangle((X0, Y0, X1, Y1), fill=(34, 36, 44))
    d.rectangle((X0 + 5, Y0 + 5, X1 - 5, Y1 - 5), fill=(235, 238, 244))
    d.rectangle((X0 + 5, Y0 + 5, X1 - 5, Y0 + 44), fill=(28, 60, 120))
    for i in range(18): d.point((X0 + 10 + i * 5, Y0 + 12 + (i * 7) % 26), fill=(70, 110, 180))
    d.rectangle((178, Y0 + 7, 198, Y0 + 10), fill=BLACK)
    return im


AV = (188, 66, 26)  # avatar centre logical, radius
def p02(t, T=5.4):
    global PHONE2
    if PHONE2 is None: PHONE2 = phone2_bg()
    im = PHONE2.copy(); d = ImageDraw.Draw(im)
    cx, cy, r = AV
    changed = t >= 2.3
    d.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill=BLACK)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(235, 238, 244) if not changed else (46, 214, 98))
    if not changed:
        d.ellipse((cx - 8, cy - 14, cx + 8, cy + 2), fill=(170, 176, 190))
        d.pieslice((cx - 18, cy + 4, cx + 18, cy + 40), 180, 360, fill=(170, 176, 190))
    draw_text(im, '@YOU' if not changed else '@WEIRDCAT', 188 - text_w('@YOU' if not changed else '@WEIRDCAT') // 2, 98, (30, 34, 44))
    draw_text(im, '0 LIKES' if not changed else '1K LIKES', 188 - text_w('0 LIKES' if not changed else '1K LIKES') // 2, 110, (120, 126, 140))
    BTN = (150, 128, 226, 146)
    press = 1.75 <= t < 2.0
    button(d, im, *BTN, 'NEW PFP', (40, 150, 240), (20, 80, 140), hover=1.2 < t < 2.3, press=press)
    for i in range(3):
        d.rectangle((150, 156 + i * 16, 226, 166 + i * 16), fill=(220, 224, 232))
        d.rectangle((154, 159 + i * 16, 180 + (i * 17) % 30, 162 + i * 16), fill=(180, 186, 198))
    fr = up(im)
    if changed:
        # paste the cat face into the avatar circle
        src = cell('c07', 4, 1); bb = src.getbbox()
        hh = int((bb[3] - bb[1]) * 0.62)
        head = src.crop((bb[0], bb[1], bb[2], bb[1] + hh))
        D = r * 2 * K; s_ = (D * 0.95) / max(head.size)
        head = head.resize((int(head.width * s_), int(head.height * s_)), Image.NEAREST)
        mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((0, 0, D - 1, D - 1), fill=255)
        tile = Image.new('RGBA', mask.size, (46, 214, 98, 255))
        tile.alpha_composite(head, ((D - head.width) // 2, D - head.height + 6))
        fr.paste(tile, ((cx - r) * K, (cy - r) * K), Image.composite(tile.getchannel('A'), Image.new('L', mask.size, 0), mask))
        if t < 2.6:
            a = int(255 * (1 - (t - 2.3) / 0.3))
            fr.alpha_composite(Image.new('RGBA', fr.size, (255, 255, 255, a)))
        for j in range(4):
            ph = (t * 1.1 + j / 4) % 1
            ang = j * 1.6 + t
            sparkle(fr, cx * K + math.cos(ang) * (r * K + 30 + 30 * ph), cy * K + math.sin(ang) * (r * K + 30 + 30 * ph), 6)
    cur = path(t, [(0, 400, 300), (0.9, 640, 420), (1.4, 760, 540), (2.6, 760, 540), (3.4, 900, 700), (T, 900, 700)])
    px, py, k = 300, 905, 1.5
    seq = [(0, 4), (0.4, 5), (2.3, 2), (3.1, 4), (4.4, 5)]
    dd = blink_dir(t, seq)
    lift = hop(t, 2.35, 0.35, 40)
    paste_k(fr, 'c07', dd, px, py - lift, k)
    if 2.5 < t < 4.6:
        for j in range(3):
            ph = ((t - 2.5) * 0.9 + j / 3) % 1
            sprite(fr, HEART, int(px - 150 + 60 * j + 30 * math.sin(ph * 6)) // 8 * 8, int(440 - 200 * ph) // 8 * 8, 8)
    return finish(fr, 'NEW PFP WHO DIS', cur if t < 2.8 else None, pressed=press)


# ------------------------------------------------------------------ 03 CODES (laptop pet 22)
DESK3 = None
CODE_COLS = [(90, 190, 255), (46, 214, 98), (252, 212, 40), (240, 120, 70), (200, 204, 214)]
def desk3_bg():
    im = lg(col=(16, 28, 40)); d = ImageDraw.Draw(im)
    for y in range(0, 170, 8):
        for x in range((y // 8) % 2 * 4, L, 8): d.point((x, y), fill=(20, 34, 48))
    # window with night city
    d.rectangle((8, 20, 72, 100), fill=BLACK); d.rectangle((10, 22, 70, 98), fill=(10, 18, 44))
    stars(d, 5, 0, 1)
    r = random.Random(3)
    for x in range(10, 70, 9):
        h = r.randint(20, 50); d.rectangle((x, 98 - h, x + 7, 98), fill=(6, 10, 24))
        for wy in range(100 - h, 96, 5):
            if r.random() < .5: d.point((x + 3, wy), fill=(250, 210, 90))
    d.line((40, 22, 40, 98), fill=BLACK); d.line((10, 60, 70, 60), fill=BLACK)
    # desk
    d.rectangle((0, 169, L, L), fill=BLACK); d.rectangle((0, 170, L, L), fill=WOOD_D); d.rectangle((0, 170, L, 173), fill=WOOD_HI)
    return im


def p03(t, T=5.4):
    global DESK3
    if DESK3 is None: DESK3 = desk3_bg()
    im = DESK3.copy(); d = ImageDraw.Draw(im)
    # monitor on the right with scrolling code
    MX0, MY0, MX1, MY1 = 96, 16, 246, 108
    d.rectangle((MX0 - 4, MY0 - 4, MX1 + 4, MY1 + 6), fill=BLACK); d.rectangle((MX0 - 3, MY0 - 3, MX1 + 3, MY1 + 5), fill=BEZ)
    d.rectangle((MX0, MY0, MX1, MY1), fill=CHAR)
    d.rectangle((166, MY1 + 6, 176, 169), fill=BEZ)
    done = t >= 3.6
    r = random.Random(11)
    lines = []
    for i in range(60):
        ind = r.choice([0, 0, 6, 6, 12, 18]); segs = []
        x = 4 + ind
        for _ in range(r.randint(1, 4)):
            w = r.randint(6, 26); segs.append((x, w, r.choice(CODE_COLS))); x += w + 4
        lines.append(segs)
    shown = int(min(t, 3.6) * 9) if not done else 0
    first = max(0, shown - 10)
    for row, li in enumerate(range(first, shown)):
        y = MY0 + 4 + row * 8
        for x, w, c in lines[li]:
            d.rectangle((MX0 + x, y, MX0 + min(x + w, 140), y + 3), fill=c)
    if not done and int(t * 4) % 2:
        y = MY0 + 4 + min(shown - first, 10) * 8
        if y < MY1 - 4: d.rectangle((MX0 + 4, y, MX0 + 7, y + 4), fill=WHITE)
    # mug
    MX = 200
    d.rectangle((MX, 150, MX + 20, 170), fill=BLACK); d.rectangle((MX + 2, 152, MX + 18, 169), fill=(230, 230, 236)); d.rectangle((MX + 18, 156, MX + 24, 164), outline=BLACK)
    d.rectangle((MX + 3, 153, MX + 17, 156), fill=(90, 56, 30))
    for j in range(2):
        ph = (t * 0.8 + j * 0.5) % 1
        d.point((MX + 8 + j * 4 + int(2 * math.sin(ph * 9)), int(146 - 18 * ph)), fill=(200, 200, 210))
    fr = up(im)
    if done:
        big_text(fr, 'BUILD OK', (MX0 + MX1) * 2, 170, 11, GREEN)
        big_text(fr, 'NFT DEPLOYED', (MX0 + MX1) * 2, 290, 6, WHITE)
        sprite(fr, CHECK, 450, 330, 10)
    px, py = 330, 905
    row, col = 7, (int(t * 10) % 6 if not done else 0)
    paste_atlas(fr, '22', row, col, px, py - (hop(t, 3.65, 0.3, 30) or 0), 2.9)
    if done:
        for j in range(3):
            ph = ((t - 3.6) * 0.9 + j / 3) % 1
            sprite(fr, HEART, int(px - 160 + 110 * j) // 8 * 8, int(380 - 160 * ph) // 8 * 8, 8)
    return finish(fr, 'MY NFT CODES NOW')


# ------------------------------------------------------------------ 04 COIN FLIP (Weirdo c18)
COIN = Image.open('weirdcats_coin.png').convert('RGBA')
SHOP4 = None
def shop4_bg():
    im = lg(col=(14, 52, 48)); d = ImageDraw.Draw(im)
    for y in range(0, 196, 8):
        for x in range((y // 8) % 2 * 4, L, 8): d.point((x, y), fill=(18, 62, 58))
    d.rectangle((0, 196, L, L), fill=BLACK); d.rectangle((0, 197, L, L), fill=(70, 74, 86)); d.rectangle((0, 197, L, 200), fill=(110, 116, 130))
    # hanging price board
    d.line((150, 0, 150, 18), fill=BLACK); d.line((226, 0, 226, 18), fill=BLACK)
    d.rectangle((134, 18, 244, 62), fill=BLACK); d.rectangle((136, 20, 242, 60), fill=(240, 228, 196))
    d.rectangle((136, 20, 242, 30), fill=RED)
    draw_text(im, 'MINT PRICE', 189 - text_w('MINT PRICE') // 2, 22, WHITE)
    return im


def coin_at(t, t0, dur, x0, y0, peak):
    k = (t - t0) / dur
    if not (0 <= k <= 1): return None
    y = y0 - 4 * peak * k * (1 - k)
    return x0, y, abs(math.cos(k * math.pi * 6))


def p04(t, T=5.4):
    global SHOP4
    if SHOP4 is None: SHOP4 = shop4_bg()
    im = SHOP4.copy()
    fr = up(im)
    big_text(fr, '0.0015 ETH', 756, 182, 5, (240, 228, 196))
    px, py, k = 420, 900, 1.5
    hx, hy = head_k(px, py, k)
    c = coin_at(t, 0.5, 1.5, 640, 690, 520) or coin_at(t, 2.4, 1.5, 640, 690, 600)
    if c:
        dd = look(hx, hy, c[0], c[1], dead=20)
    else:
        dd = 4 if t > 4.0 else 5
    lift = hop(t, 4.0, 0.3, 30)
    paste_k(fr, 'c18', dd, px, py - lift, k)
    if c:
        w = max(8, int(120 * c[2])) // 4 * 4
        cim = COIN.resize((w, 120), Image.NEAREST)
        fr.alpha_composite(cim, (int(c[0] - w / 2), int(c[1] - 60)))
    elif t >= 3.9:
        fr.alpha_composite(COIN.resize((120, 120), Image.NEAREST), (580, 630))
        if t < 4.3: burst(fr, 640, 690, 90 + 160 * (t - 3.9), YEL, 10)
    return finish(fr, 'CHANGE IN MY POCKET')


# ------------------------------------------------------------------ 05 HOLDERS ONLY (wc0044 bag head)
CLUB = None
def club_bg():
    im = lg(col=(40, 22, 18)); d = ImageDraw.Draw(im)
    for y in range(0, 200, 8):
        off = (y // 8) % 2 * 8
        for x in range(-8 + off, L, 16):
            d.rectangle((x + 1, y + 1, x + 14, y + 6), fill=(64, 34, 26))
    # door
    d.rectangle((92, 70, 164, 200), fill=BLACK); d.rectangle((96, 74, 160, 200), fill=(250, 210, 120))
    d.rectangle((100, 78, 156, 200), fill=(255, 232, 160))
    d.rectangle((0, 200, L, L), fill=BLACK); d.rectangle((0, 201, L, L), fill=(30, 32, 38))
    # red carpet
    d.polygon([(96, 201), (160, 201), (196, L), (60, L)], fill=(170, 20, 30))
    d.polygon([(100, 201), (156, 201), (188, L), (68, L)], fill=(196, 30, 40))
    return im


def p05(t, T=5.6):
    global CLUB
    if CLUB is None: CLUB = club_bg()
    im = CLUB.copy(); d = ImageDraw.Draw(im)
    # rope posts at x 52 and 204, rope unhooks from the right post at t=2.4
    for x in (52, 204):
        d.rectangle((x - 3, 168, x + 3, 214), fill=BLACK); d.rectangle((x - 2, 168, x + 2, 213), fill=(220, 170, 60))
        d.ellipse((x - 5, 162, x + 5, 172), fill=(240, 196, 80), outline=BLACK)
        d.rectangle((x - 7, 212, x + 7, 216), fill=BLACK)
    open_k = ease((t - 2.4) / 0.6)
    pts = []
    for i in range(21):
        u = i / 20
        x = 52 + (204 - 52) * u * (1 - open_k) + 0 * open_k
        y = 172 + 18 * math.sin(math.pi * u) * (1 - open_k) + (u * 40) * open_k
        x = x if open_k < 1 else 52 + 4 * math.sin(u * 3)
        pts.append((x, y))
    for w, c in ((4, BLACK), (2, (200, 20, 34))):
        d.line(pts, fill=c, width=w)
    fr = up(im)
    # neon sign flicker
    neon = (60, 230, 255) if not (0.6 < t < 0.7 or 1.3 < t < 1.36) else (20, 70, 90)
    big_text(fr, 'HOLDERS ONLY', 512, 200, 9, neon)
    # wallet check badge
    if 1.0 <= t < 2.4:
        dots = '.' * (1 + int(t * 4) % 3)
        big_text(fr, 'WALLET CHECK' + dots, 512, 290, 5, WHITE)
    elif t >= 2.4:
        big_text(fr, 'HOLDER', 512, 290, 6, GREEN)
    # cat walks into the door after 3.6
    walk = ease((t - 3.7) / 1.2)
    k = 1.45 - 0.75 * walk
    px = 512; py = 905 - 110 * walk
    seq = [(0, 1), (1.0, 4), (2.4, 2), (2.9, 4), (3.6, 1)]
    dd = blink_dir(t, seq)
    if walk < 0.98:
        paste_k(fr, 'wc0044', dd, px, py - hop(t, 2.9, 0.3, 30), k)
    return finish(fr, 'HOLDERS ONLY')


# ------------------------------------------------------------------ 06 MINE. (Glitch c09 + hand)
ROOM6 = None
def room6_bg():
    im = lg(col=(24, 42, 56)); d = ImageDraw.Draw(im)
    for x in range(0, L, 16): d.line((x, 0, x, 190), fill=(28, 48, 64))
    d.rectangle((0, 190, L, L), fill=BLACK); d.rectangle((0, 191, L, L), fill=(84, 54, 32)); d.rectangle((0, 191, L, 194), fill=(120, 80, 48))
    # frame
    d.rectangle((84, 18, 172, 112), fill=BLACK); d.rectangle((86, 20, 170, 110), fill=(220, 170, 60)); d.rectangle((90, 24, 166, 106), fill=(180, 130, 40))
    d.rectangle((93, 27, 163, 103), fill=(30, 110, 150))
    return im


def p06(t, T=5.2):
    global ROOM6
    if ROOM6 is None:
        ROOM6 = up(room6_bg())
        ROOM6.alpha_composite(cell_k('c09', 4, 0.62), (512 - 124, 108))
    fr = ROOM6.copy()
    # hand path (fingertip)
    if t < 2.3: hand = path(t, [(0, 1180, 260), (0.6, 1180, 260), (2.3, 650, 280)])
    elif t < 2.6: hand = (650 + 4 * math.sin(t * 80), 280)
    else: hand = path(t, [(2.6, 650, 280), (3.0, 1250, 200)])
    seq_look = t < 2.4
    px, py, k = 470, 905, 1.55
    hx, hy = head_k(px, py, k)
    if t < 0.8: dd = 4
    elif seq_look: dd = look(hx, hy, hand[0], hand[1], dead=10)
    elif t < 3.6: dd = 5
    else: dd = 4
    lift = hop(t, 2.4, 0.25, 50)
    sh = (random.Random(int(t * 30)).randint(-8, 8), random.Random(int(t * 31)).randint(-8, 8)) if 2.4 <= t < 2.75 else (0, 0)
    # arm + hand
    d = ImageDraw.Draw(fr)
    hx0, hy0 = int(hand[0]) // 4 * 4, int(hand[1]) // 4 * 4
    d.rectangle((hx0 + 90, hy0 - 44, max(1100, hx0 + 100), hy0 + 52), fill=BLACK)
    d.rectangle((hx0 + 94, hy0 - 40, max(1100, hx0 + 100), hy0 + 48), fill=(60, 70, 96))
    d.rectangle((hx0 - 4, hy0 - 36, hx0 + 100, hy0 + 44), fill=BLACK)
    d.rectangle((hx0, hy0 - 32, hx0 + 96, hy0 + 40), fill=(236, 186, 150))
    for i in range(3):
        d.rectangle((hx0 - 36, hy0 - 32 + i * 24, hx0 + 4, hy0 - 12 + i * 24), fill=BLACK)
        d.rectangle((hx0 - 32, hy0 - 28 + i * 24, hx0 + 4, hy0 - 16 + i * 24), fill=(236, 186, 150))
    paste_k(fr, 'c09', dd, px, py - lift, k)
    if 2.4 <= t < 3.6:
        sprite(fr, BANG, 680, 430, 14)
        big_text(fr, 'HSSS!', 790, 560, 9, RED)
    return finish(fr, 'MINE.', shake=sh)


# ------------------------------------------------------------------ 07 IT LOOKS BACK (wc0702 in a frame + magnifier)
GAL = None
def gal_bg():
    im = lg(col=(12, 13, 15)); d = ImageDraw.Draw(im)
    for y in range(0, 210, 4):
        d.line((0, y, L, y), fill=(14, 15, 18) if y % 8 else (16, 17, 20))
    d.rectangle((0, 214, L, L), fill=(22, 24, 28))
    d.rectangle((46, 12, 210, 182), fill=BLACK); d.rectangle((48, 14, 208, 180), fill=(220, 170, 60)); d.rectangle((54, 20, 202, 174), fill=(170, 120, 36))
    d.rectangle((58, 24, 198, 170), fill=(60, 130, 180))
    d.rectangle((98, 192, 158, 206), fill=BLACK); d.rectangle((99, 193, 157, 205), fill=(230, 230, 236))
    draw_text(im, 'WEIRD CAT', 128 - text_w('WEIRD CAT') // 2, 196, (30, 34, 44))
    # spotlights from the ceiling
    return im


def p07(t, T=5.6):
    global GAL
    if GAL is None: GAL = up(gal_bg())
    fr = GAL.copy()
    lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([(420, 0), (604, 0), (900, 760), (124, 760)], fill=(255, 240, 200, 26))
    fr.alpha_composite(lay)
    mag = path(t, [(0, 1150, 760), (0.8, 330, 360), (1.6, 700, 330), (2.4, 640, 640), (3.1, 380, 600), (3.8, 520, 420), (4.6, 520, 420), (T, 1150, 760)])
    px, py, k = 512, 668, 1.4
    hx, hy = head_k(px, py, k)
    dd = look(hx, hy, mag[0], mag[1], dead=30) if t < 3.8 else 4
    # clip the cat inside the canvas area
    canvas = Image.new('RGBA', fr.size, (0, 0, 0, 0))
    paste_k(canvas, 'wc0702', dd, px, py, k)
    m = Image.new('L', fr.size, 0); ImageDraw.Draw(m).rectangle((232, 96, 795, 683), fill=255)
    a = Image.fromarray(np.minimum(np.array(canvas.getchannel('A')), np.array(m)))
    canvas.putalpha(a); fr.alpha_composite(canvas)
    if 3.9 < t < 4.7:
        sprite(fr, BANG, 760, 150, 12)
    # magnifier: lens glare + ring + handle
    d = ImageDraw.Draw(fr); R = 110
    x, y = int(mag[0]) // 4 * 4, int(mag[1]) // 4 * 4
    lens = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lens)
    ld.ellipse((x - R, y - R, x + R, y + R), fill=(200, 230, 255, 46))
    ld.rectangle((x - 60, y - 70, x - 36, y - 46), fill=(255, 255, 255, 140))
    fr.alpha_composite(lens)
    d.ellipse((x - R - 14, y - R - 14, x + R + 14, y + R + 14), outline=BLACK, width=10)
    d.ellipse((x - R - 6, y - R - 6, x + R + 6, y + R + 6), outline=(200, 204, 214), width=8)
    for i in range(10):
        cx, cy = x + 92 + i * 14, y + 92 + i * 14
        d.rectangle((cx - 16, cy - 16, cx + 16, cy + 16), fill=BLACK)
    for i in range(10):
        cx, cy = x + 92 + i * 14, y + 92 + i * 14
        d.rectangle((cx - 11, cy - 11, cx + 11, cy + 11), fill=(120, 70, 36))
    return finish(fr, 'IT LOOKS BACK')


# ------------------------------------------------------------------ 08 TELL A FRIEND (Beanie c10 + megaphone)
PARK = None
def park_bg():
    im = lg(col=(60, 140, 200)); d = ImageDraw.Draw(im)
    for i, c in enumerate([(60, 140, 200), (80, 160, 214), (110, 184, 226)]):
        d.rectangle((0, 50 * i, L, L), fill=c)
    d.ellipse((190, 20, 230, 60), fill=(255, 230, 120))
    for cx, cy in ((40, 40), (120, 26)):
        for dx, r in ((0, 10), (12, 14), (26, 9)):
            d.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=WHITE)
    r = random.Random(2)
    for x in range(-10, L, 22):
        h = r.randint(20, 40); d.ellipse((x, 160 - h, x + 40, 190), fill=(30, 110, 60))
    d.rectangle((0, 178, L, L), fill=(40, 140, 70)); d.rectangle((0, 178, L, 181), fill=(70, 170, 90))
    # crate
    d.rectangle((70, 186, 186, 236), fill=BLACK); d.rectangle((72, 188, 184, 234), fill=(160, 110, 60))
    for y in (200, 214): d.line((72, y, 184, y), fill=(120, 80, 40))
    d.line((72, 188, 184, 234), fill=(120, 80, 40)); d.line((184, 188, 72, 234), fill=(120, 80, 40))
    return im


MEGA = ["......XX", "....XXWX", "XXXXWWWX", "XRRXWWWX", "XRRXWWWX", "XXXXWWWX", "....XXWX", "......XX"]
WORDS = ['WEIRD CATS', '0.0015', 'GO MINT', 'TRUST ME']
def p08(t, T=5.6):
    global PARK
    if PARK is None: PARK = up(park_bg())
    fr = PARK.copy()
    px, py, k = 500, 750, 1.3
    shouting = 0.4 < t < 4.2
    dd = 5 if shouting else 4
    bob = 6 if shouting and int(t * 8) % 2 else 0
    paste_k(fr, 'c10', dd, px, py - bob, k)
    hx, hy = head_k(px, py, k)
    if shouting:
        sprite(fr, MEGA, 640, int(hy - 30 - bob) // 2 * 2, 16)
        d = ImageDraw.Draw(fr)
        for j in range(3):
            ph = (t * 1.4 + j / 3) % 1
            rr = 40 + 220 * ph; cx, cy = 780, hy + 30
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -40, 40, fill=BLACK, width=14)
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -38, 38, fill=WHITE, width=6)
        i = int((t - 0.4) / 0.95) % len(WORDS)
        ph = ((t - 0.4) % 0.95) / 0.95
        big_text(fr, WORDS[i], 760 - 20 * (1 - ph), int(180 + 40 * (1 - ph)), 7, YEL)
    else:
        if t >= 4.2:
            sparkle(fr, 680, 380, 6); sparkle(fr, 330, 330, 6)
    return finish(fr, 'TELL A FRIEND')


# ------------------------------------------------------------------ 09 JUST ONE MORE (frog hat on the MINT button)
ARC = None
def arc_bg():
    im = lg(col=(14, 20, 44)); d = ImageDraw.Draw(im)
    for y in range(0, 200, 8):
        for x in range((y // 8) % 2 * 4, L, 8): d.point((x, y), fill=(20, 28, 58))
    d.rectangle((0, 206, L, L), fill=BLACK); d.rectangle((0, 207, L, L), fill=(30, 34, 46))
    for x in range(0, L, 16): d.rectangle((x, 207, x + 7, L), fill=(36, 40, 54))
    # counter screen
    d.rectangle((70, 14, 186, 62), fill=BLACK); d.rectangle((72, 16, 184, 60), fill=BEZ); d.rectangle((76, 20, 180, 56), fill=CHAR)
    # pedestal
    d.rectangle((86, 180, 170, 210), fill=BLACK); d.rectangle((88, 182, 168, 210), fill=(70, 76, 90)); d.rectangle((88, 182, 168, 186), fill=(100, 108, 124))
    return im


PRESSES = [0.6, 1.3, 1.9, 2.4, 2.85, 3.25, 3.6]
def p09(t, T=5.4):
    global ARC
    if ARC is None: ARC = arc_bg()
    im = ARC.copy(); d = ImageDraw.Draw(im)
    n = sum(1 for p in PRESSES if t >= p + 0.12)
    pressed = any(p + 0.08 <= t < p + 0.2 for p in PRESSES)
    by = 176 if not pressed else 180
    d.rectangle((96, by - 8, 160, 182), fill=BLACK); d.rectangle((98, by - 6, 158, 182), fill=RED_D); d.rectangle((98, by - 6, 158, by - 1), fill=RED)
    for i in range(8):
        on = (int(t * 6) + i) % 2
        d.rectangle((70 + i * 15, 8, 74 + i * 15, 11), fill=YEL if on else (90, 80, 30))
    fr = up(im)
    big_text(fr, 'MINTED X' + str(n), 512, 150, 7, GREEN if n else WHITE)
    big_text(fr, 'MINT', 512, 708 if not pressed else 722, 6, WHITE)
    # cat hops on the button
    px, k = 512, 1.05
    base = 690
    lift = 0
    for p in PRESSES:
        lift = max(lift, hop(t, p - 0.25, 0.33, 120) or 0)
    if t < PRESSES[0] - 0.25: lift = 0
    after = t > 3.9
    dd = 7 if not after else (4 if t < 4.6 else 1)
    paste_k(fr, 'cfrog-hat', dd, px, base - lift + (12 if pressed else 0), k)
    for p in PRESSES:
        if p + 0.1 <= t < p + 0.8:
            ph = (t - p - 0.1) / 0.7
            big_text(fr, '+1', int(660 + 40 * ((PRESSES.index(p) % 2) * 2 - 1) * ph), int(560 - 220 * ph), 6, YEL)
    if after:
        for j in range(3):
            ph = (t * 0.8 + j / 3) % 1
            sprite(fr, DROPS, int(380 - 30 * j) // 8 * 8, int(380 + 120 * ph) // 8 * 8, 8)
    return finish(fr, 'JUST ONE MORE')


DROPS = ["..X..", ".XBX.", "XBBBX", "XBWBX", ".XXX."]


# ------------------------------------------------------------------ 10 STAY WEIRD (mirror, aura reflection)
BATH = None
def bath_bg():
    im = lg(col=(62, 104, 116)); d = ImageDraw.Draw(im)
    for y in range(0, 200, 16):
        for x in range(0, L, 16):
            d.rectangle((x, y, x + 15, y + 15), outline=(50, 88, 100))
    d.rectangle((0, 200, L, L), fill=BLACK); d.rectangle((0, 201, L, L), fill=(150, 158, 170)); d.rectangle((0, 201, L, 204), fill=(190, 196, 206))
    # mirror on the right
    d.rectangle((126, 22, 236, 198), fill=BLACK); d.rectangle((128, 24, 234, 196), fill=(200, 204, 214)); d.rectangle((134, 30, 228, 190), fill=(18, 30, 44))
    for i in range(6): d.point((140 + i * 3, 40 + i * 5), fill=(60, 80, 100))
    return im


AURA = [(60, 230, 255), (46, 214, 98), (252, 212, 40), (255, 120, 60)]
def p10(t, T=5.6):
    global BATH
    if BATH is None: BATH = up(bath_bg())
    fr = BATH.copy()
    # reflection inside the mirror (clip)
    ref = Image.new('RGBA', fr.size, (0, 0, 0, 0))
    rx, ry, k = 724, 760, 1.15
    rd = 3 if t < 2.6 else 4  # reflection looks back at the cat, then at the camera first
    col = AURA[int(t * 3) % 4]
    glow(ref, 'wc0305', rd, rx, ry, k, (0, 0, 0), r=18)
    glow(ref, 'wc0305', rd, rx, ry, k, col, r=14)
    paste_k(ref, 'wc0305', rd, rx, ry, k)
    if t > 2.6:
        for j in range(4):
            ph = (t * 1.2 + j / 4) % 1
            sparkle(ref, rx - 160 + j * 100, ry - 380 - 120 * ph, 6)
    m = Image.new('L', fr.size, 0); ImageDraw.Draw(m).rectangle((536, 120, 911, 759), fill=255)
    ref.putalpha(Image.fromarray(np.minimum(np.array(ref.getchannel('A')), np.array(m))))
    fr.alpha_composite(ref)
    # glass glare
    lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(560, 120), (620, 120), (540, 260), (536, 200)], fill=(255, 255, 255, 50)); fr.alpha_composite(lay)
    # the real cat on the left
    px, py, kk = 270, 905, 1.5
    dd = 5 if t < 3.6 else (3 if t < 4.1 else 4)
    lift = hop(t, 3.6, 0.3, 40)
    paste_k(fr, 'wc0305', dd, px, py - lift, kk)
    if 3.6 <= t < 4.3: sprite(fr, BANG, 420, 300, 14)
    return finish(fr, 'STAY WEIRD')


PIECES = {
    '01_always_this_weird': (p01, 5.4), '02_new_pfp_who_dis': (p02, 5.4), '03_my_nft_codes_now': (p03, 5.4),
    '04_change_in_my_pocket': (p04, 5.4), '05_holders_only': (p05, 5.6), '06_mine': (p06, 5.2),
    '07_it_looks_back': (p07, 5.6), '08_tell_a_friend': (p08, 5.6), '09_just_one_more': (p09, 5.4),
    '10_stay_weird': (p10, 5.6),
}


def render(name, out_dir='out'):
    fn, T = PIECES[name]
    frames = [fn(i / FPS) for i in range(int(T * FPS))]
    os.makedirs(out_dir, exist_ok=True)
    save_gif(frames, f'{out_dir}/weirdcats_v27_{name}.gif', FPS)
    return frames


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for nm in sys.argv[1:] or list(PIECES):
        if nm.endswith('?'): continue
        fn, T = PIECES[nm]
        if os.environ.get('SHEET_ONLY'):
            fr = [fn(x) for x in np.linspace(0, T - 0.07, 8)]
        else:
            fr = render(nm)
            fr = [fr[k] for k in np.linspace(0, len(fr) - 1, 8).astype(int)]
        sh = Image.new('RGB', (4 * 320, 2 * 320))
        for i, f in enumerate(fr):
            sh.paste(f.convert('RGB').resize((320, 320), Image.LANCZOS), ((i % 4) * 320, (i // 4) * 320))
        sh.save(f'out/sheet_{nm}.png'); print(nm, 'ok', flush=True)
