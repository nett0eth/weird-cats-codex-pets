"""Batch 26 v2: every GIF gets its own scene, framing and cat."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw
from engine import *
from pieces import (ease, path, S, to_scr, series, SER_CHOP, draw_chart, finish, inside, PAWY,
                    HEART, DROP, ZED, STAR, BANG, sprite, plain, head_dir, hop, p01, p09 as _p09)

FPS = 15
_AT = {}


def atlas(pid, row, col, k=2.0):
    key = (pid, row, col, k)
    if key not in _AT:
        sh = np.array(Image.open(f'atlas/{pid}.webp').convert('RGBA'))
        c = despeck(sh[row * 208:(row + 1) * 208, col * 192:(col + 1) * 192].copy())
        im = Image.fromarray(c)
        _AT[key] = im.resize((round(192 * k), round(208 * k)), Image.NEAREST)
    return _AT[key]


def paste_atlas(fr, pid, row, col, px, py, k=2.0):
    """paw bottom-centre at (px, py)."""
    im = atlas(pid, row, col, k)
    fr.alpha_composite(im, (int(round(px - 95 * k)), int(round(py - 197 * k))))


def paste_cat_k(fr, pid, d, px, py, k):
    c = cell(pid, d, 1)
    if k != 1:
        key = (pid, d, k)
        if key not in SHEETS:
            SHEETS[key] = cell(pid, d, 1).resize((round(400 * k), round(400 * k)), Image.NEAREST)
        c = SHEETS[key]
    fr.alpha_composite(c, (int(round(px - ANCH[0] * k)), int(round(py - ANCH[1] * k))))


def head_k(px, py, k):
    return px, py - (394 - 250) * k


def lg(w=L, h=L, col=NAVY):
    return Image.new('RGB', (w, h), col)


def stars(d, seed, n, ymax, col=(200, 210, 255)):
    r = random.Random(seed)
    for _ in range(n):
        d.point((r.randrange(L), r.randrange(ymax)), fill=col)


# ------------------------------------------------------------------ 02 PHONE (Beanie, 1.5x)
def p02(t, T=5.0):
    k = 1.5
    PX0, PY0, PX1 = 44, 10, 212
    BUY = (60, 104, 124, 124); SELL = (132, 104, 196, 124)
    def bp(x, y): return (PX0 + x) * K, (PY0 + y) * K
    cur = path(t, [(0, 380, 260), (0.6, 600, 330), (1.2, 650, 460), (1.8, 660, 460), (2.4, 370, 455), (4.2, 370, 455), (T, 380, 260)])
    onbuy = BUY[0] * K <= cur[0] <= BUY[2] * K and BUY[1] * K <= cur[1] <= BUY[3] * K
    onsell = SELL[0] * K <= cur[0] <= SELL[2] * K and SELL[1] * K <= cur[1] <= SELL[3] * K
    click = onbuy and (3.0 <= t < 3.15 or 3.5 <= t < 3.65)
    im = lg(col=(10, 60, 50)); d = ImageDraw.Draw(im)
    for y in range(0, L, 6):
        for x in range((y // 6) % 2 * 3, L, 6): d.point((x, y), fill=(14, 72, 60))
    # phone body
    d.rectangle((PX0 - 2, PY0 - 2, PX1 + 2, L + 10), fill=BLACK)
    d.rectangle((PX0, PY0, PX1, L + 10), fill=(34, 36, 44))
    d.rectangle((PX0 + 6, PY0 + 6, PX1 - 6, L + 10), fill=CHAR)
    d.rectangle((118, PY0 + 8, 138, PY0 + 12), fill=BLACK)  # notch
    # app
    draw_text(im, '$WEIRD', 54, 24, WHITE)
    draw_text(im, '0.0031', 150, 24, GREEN)
    scr = Image.new('RGB', (148, 62), CHAR); draw_chart(scr, SER_CHOP, x0=3, step=7, title=None); im.paste(scr, (54, 36))
    button(d, im, *BUY, 'BUY', GREEN, GREEN_D, hover=onbuy, press=click)
    button(d, im, *SELL, 'SELL', RED, RED_D, hover=onsell)
    fr = up(im)
    px = 512; py = 900
    lift = hop(t, 2.45, 0.35, 40)
    awake = 2.4 <= t < 4.35
    hx, hy = head_k(px, py - lift, k)
    dd = look(hx, hy, cur[0] + 10, cur[1] + 10) if awake else 6
    paste_cat_k(fr, 'c10', dd, px, py - lift, k)
    if awake and t > 2.6:
        for j in range(3):
            ph = ((t - 2.6) * 0.9 + j / 3) % 1
            sprite(fr, HEART, int(hx + 130 + 40 * math.sin(ph * 6 + j)) // 8 * 8, int(hy - 80 - 200 * ph) // 8 * 8, 8)
    return finish(fr, "NOW WE'RE TALKING", cur, pressed=click)


# ------------------------------------------------------------------ 03 CITY (Glitch on a rooftop)
def city_bg():
    im = lg(col=(8, 14, 36)); d = ImageDraw.Draw(im)
    for i, c in enumerate([(8, 14, 36), (10, 20, 46), (12, 26, 58), (16, 34, 70)]):
        d.rectangle((0, i * 45, L, L), fill=c)
    stars(d, 4, 60, 120)
    d.ellipse((24, 34, 44, 54), fill=(240, 236, 210)); d.ellipse((30, 36, 46, 52), fill=(16, 26, 58))  # crescent
    r = random.Random(9); x = 0
    while x < L:
        w = r.randint(14, 30); h = r.randint(40, 110)
        d.rectangle((x, 200 - h, x + w, 210), fill=(6, 10, 22))
        for wy in range(200 - h + 6, 200, 8):
            for wx in range(x + 3, x + w - 3, 6):
                if r.random() < 0.35: d.rectangle((wx, wy, wx + 1, wy + 2), fill=(250, 210, 90))
        x += w + r.randint(0, 4)
    # foreground roof
    d.rectangle((0, 204, L, L), fill=BLACK); d.rectangle((0, 205, L, L), fill=(52, 56, 66)); d.rectangle((0, 205, L, 208), fill=(84, 90, 104))
    return im


CITY = None
def p03(t, T=5.2):
    global CITY
    if CITY is None: CITY = city_bg()
    im = CITY.copy(); d = ImageDraw.Draw(im)
    cx0, cx1, base = 176, 204, 204
    if t < 2.2: top = base - 170 * ease(t / 2.2) ** 1.2; red = False; h = None
    elif t < 2.7: top = base - 170 + 2 * math.sin(t * 50); red = False
    else:
        red = True; k = ease((t - 2.7) / 0.6); top = base - 170 + 170 * k
    col, colD = (RED, RED_D) if red else (GREEN, GREEN_D)
    if top < base - 2:
        d.rectangle((cx0 - 1, top - 1, cx1 + 1, base), fill=BLACK)
        d.rectangle((cx0, top, cx1, base), fill=col); d.rectangle((cx0, top, cx0 + 3, base), fill=tuple(min(255, v + 60) for v in col))
        for wy in range(int(top) + 6, base, 8):
            for wx in range(cx0 + 6, cx1 - 3, 7): d.rectangle((wx, wy, wx + 2, wy + 3), fill=colD)
        d.rectangle((189, top - 18, 191, top), fill=col)
    lab = '-99%' if red else '+420%'
    big_lab = (lab, RED if red else GREEN)
    fr = up(im)
    if t > 0.6: big_text(fr, big_lab[0], 560, 300, 12, big_lab[1])
    if 3.2 <= t <= 3.7: burst(fr, 760, 812, 60 + 120 * (t - 3.2) / 0.5, (200, 200, 200), n=10)
    px = 330; py = 920
    hx, hy = cat_head(px, py)
    tgt = (760, top * K) if t < 3.4 else (760, 800)
    dd = look(hx, hy, *tgt, dead=10) if t < 4.0 else 4
    paste_cat(fr, 'c09', dd, px, py)
    return finish(fr, 'UP ONLY?', None)


# ------------------------------------------------------------------ 04 ROOM + POPUP (Tux typing)
def room_bg(seed=2, wall=(22, 40, 70)):
    im = lg(col=wall); d = ImageDraw.Draw(im)
    for y in range(0, 200, 10): d.line((0, y, L, y), fill=tuple(v - 4 for v in wall))
    # window right
    d.rectangle((196, 30, 246, 96), fill=BLACK); d.rectangle((198, 32, 244, 94), fill=(10, 16, 40))
    stars(d, seed, 10, 60, (230, 230, 255)); d.rectangle((198, 32, 244, 94), outline=(90, 70, 50))
    d.line((221, 32, 221, 94), fill=(90, 70, 50)); d.line((198, 63, 244, 63), fill=(90, 70, 50))
    # shelf left with plant
    d.rectangle((10, 70, 60, 73), fill=(90, 60, 36)); d.rectangle((18, 58, 28, 70), fill=(150, 80, 50)); d.rectangle((16, 50, 30, 58), fill=(40, 150, 70))
    # desk
    d.rectangle((0, 199, L, L), fill=BLACK); d.rectangle((0, 200, L, L), fill=WOOD_D); d.rectangle((0, 200, L, 203), fill=WOOD_HI)
    return im


ROOM4 = None
def p04(t, T=5.0):
    global ROOM4
    if ROOM4 is None: ROOM4 = room_bg()
    im = ROOM4.copy(); d = ImageDraw.Draw(im)
    W0, H0 = 30, 28
    CONF = (44, 86, 104, 104); CANC = (114, 86, 174, 104)
    cur = path(t, [(0, 640, 290), (0.8, 300, 380), (1.8, 300, 380), (2.4, 540, 385), (2.9, 530, 385), (3.5, 290, 380), (T, 300, 380)])
    jit = int(t * 15) % 3 - 1; cur = (cur[0] + jit * 2, cur[1])
    oc = CONF[0] * K <= cur[0] <= CONF[2] * K and CONF[1] * K <= cur[1] <= CONF[3] * K
    on = CANC[0] * K <= cur[0] <= CANC[2] * K and CANC[1] * K <= cur[1] <= CANC[3] * K
    d.rectangle((W0 - 2, H0 - 2, W0 + 160, H0 + 90), fill=BLACK)
    d.rectangle((W0 - 1, H0 - 1, W0 + 159, H0 + 89), fill=(220, 222, 228))
    d.rectangle((W0, H0, W0 + 158, H0 + 12), fill=(60, 66, 84))
    for i, c in enumerate([RED, YEL, GREEN]): d.rectangle((W0 + 4 + i * 7, H0 + 4, W0 + 8 + i * 7, H0 + 8), fill=c)
    draw_text(im, 'CONFIRM SWAP', W0 + 80 - text_w('CONFIRM SWAP') // 2, H0 + 3, WHITE)
    draw_text(im, 'SELL 100% OF BAG?', W0 + 80 - text_w('SELL 100% OF BAG?') // 2, H0 + 30, RED_D)
    draw_text(im, 'NO TAKE BACKS', W0 + 80 - text_w('NO TAKE BACKS') // 2, H0 + 44, (90, 96, 110))
    button(d, im, *CONF, 'CONFIRM', GREEN, GREEN_D, hover=oc)
    button(d, im, *CANC, 'CANCEL', (110, 116, 130), (70, 74, 84), hover=on)
    fr = up(im)
    px, py = 512, 930
    frozen = 1.0 < t < 4.4
    if not frozen: row, col = 7, int(t * 10) % 6
    else: row, col = 5, int(t * 8) % 8
    sx = (3 if int(t * 30) % 2 else -3) if oc and frozen else 0
    paste_atlas(fr, '05', row, col, px + sx, py, 2.5)
    if frozen:
        nd = 1 + int(min(t - 1.0, 3.0) / 0.8)
        for j in range(nd):
            ph = ((t * 0.8) + j * 0.37) % 1
            x = px + (-250 if j % 2 else 220) + (j // 2) * 24
            sprite(fr, DROP, int(x) // 8 * 8, int(560 + 140 * ph) // 8 * 8, 8)
    return finish(fr, 'JUST HOVERING', cur)


# ------------------------------------------------------------------ 05 PLATFORMER (Rusty down the red candles)
STEPS = [(34, 110), (82, 132), (130, 154), (178, 176), (226, 198)]  # (x centre, top y) logical
def plat_bg():
    im = lg(col=(20, 70, 110)); d = ImageDraw.Draw(im)
    for i, c in enumerate([(20, 70, 110), (28, 90, 136), (40, 112, 160), (56, 136, 180)]):
        d.rectangle((0, 60 * i, L, L), fill=c)
    r = random.Random(3)
    for _ in range(5):
        x, y = r.randrange(0, 230), r.randrange(10, 150)
        d.rectangle((x, y, x + 26, y + 6), fill=(220, 236, 250)); d.rectangle((x + 6, y - 4, x + 18, y), fill=(220, 236, 250))
    for x, top in STEPS:
        d.line((x, top - 10, x, top), fill=BLACK, width=3); d.line((x, top - 10, x, top), fill=RED)
        d.rectangle((x - 15, top - 1, x + 15, L), fill=BLACK)
        d.rectangle((x - 14, top, x + 14, L), fill=RED); d.rectangle((x - 14, top, x - 10, L), fill=(255, 110, 110)); d.rectangle((x + 9, top, x + 14, L), fill=RED_D)
    return im


PLAT = None
def p05(t, T=5.6):
    global PLAT
    if PLAT is None: PLAT = plat_bg()
    im = PLAT.copy(); d = ImageDraw.Draw(im)
    # cursor hops step to step: on step i during [0.7i, 0.7i+0.7)
    hopT = 0.75
    i = min(4, int(t / hopT)); f = (t - i * hopT) / hopT
    if t < 4 * hopT:
        a, b = STEPS[i], STEPS[i + 1]
        cx = a[0] + (b[0] - a[0]) * ease(f); cy = a[1] - 22 + (b[1] - a[1]) * f - 14 * math.sin(math.pi * f)
    else:
        cx, cy = STEPS[4][0] - 4, STEPS[4][1] - 22
    cur = (cx * K, cy * K)
    # cat follows one step behind, jumping
    ct = t - 0.35
    j = max(0, min(4, int(ct / hopT))); g = (ct - j * hopT) / hopT if ct > 0 else 0
    rise = 0
    if 3.3 <= t:
        rise = 120 * ease((t - 3.6) / 0.9)
    if ct < 4 * hopT and ct > 0 and j < 4:
        a, b = STEPS[j], STEPS[j + 1]
        ox = a[0] + (b[0] - a[0]) * ease(g); oy = a[1] + (b[1] - a[1]) * g - 30 * math.sin(math.pi * g)
        air = 0.15 < g < 0.85
    else:
        a = STEPS[0] if ct <= 0 else STEPS[4]; ox, oy = a; air = False
    # green candle grows under the last step after the catch
    if t > 3.6:
        x, top = STEPS[4]; ny = top - rise
        d.rectangle((x - 15, ny - 1, x + 15, L), fill=BLACK); d.rectangle((x - 14, ny, x + 14, L), fill=GREEN); d.rectangle((x - 14, ny, x - 10, L), fill=(140, 255, 170))
        d.line((x, ny - 10, x, ny), fill=GREEN)
        if t > 3.6: oy = ny if ct >= 4 * hopT else oy
    fr = up(im)
    px, py = ox * K, (oy if t <= 3.6 or ct < 4 * hopT else STEPS[4][1] - rise) * K + 4
    row = 4 if air else 0; col = int(t * 10) % (5 if air else 7)
    if t > 3.6: row, col = 8, int(t * 8) % 6
    paste_atlas(fr, '06', row, col, px, py, 1.6)
    if 3.3 <= t <= 3.7: burst(fr, STEPS[4][0] * K, (STEPS[4][1] - 30) * K, 80 + 120 * (t - 3.3) / 0.4, YEL, n=10)
    return finish(fr, 'CAUGHT THE BOTTOM', cur if t < 3.35 else None)


# ------------------------------------------------------------------ 06 FLOOR + TICKER (Weirdo chases the laser)
def floor_bg():
    im = lg(col=(30, 44, 60)); d = ImageDraw.Draw(im)
    d.rectangle((0, 150, L, L), fill=BLACK); d.rectangle((0, 152, L, L), fill=(120, 84, 52))
    for y in range(160, L, 12): d.line((0, y, L, y), fill=(100, 70, 42))
    for y in range(152, L, 12):
        for x in range((y // 12) % 2 * 30, L, 60): d.line((x, y, x, y + 12), fill=(96, 66, 40))
    d.rectangle((0, 146, L, 151), fill=(220, 220, 220))
    d.rectangle((20, 28, 236, 64), fill=BLACK); d.rectangle((22, 30, 234, 62), fill=(20, 10, 10))
    return im


FLOOR = None
TICK = '$WEIRD -69%   $WEIRD -69%   '
def p06(t, T=6.0):
    global FLOOR
    if FLOOR is None: FLOOR = floor_bg()
    im = FLOOR.copy()
    # scrolling dot-matrix ticker
    strip = Image.new('RGB', (text_w(TICK * 2, 3) + 10, 21), (20, 10, 10))
    draw_text(strip, TICK * 2, 0, 0, (255, 60, 60), unit=3)
    off = int(t * 40) % text_w(TICK, 3)
    im.paste(strip.crop((off, 0, off + 212, 21)), (22, 36))
    d = ImageDraw.Draw(im)
    for y in range(30, 62, 3): d.line((22, y, 234, y), fill=(20, 10, 10))
    pts = [(0, 130, 330), (0.7, 500, 300), (1.4, 900, 420), (2.1, 860, 700), (2.6, 780, 880), (3.5, 470, 860), (4.4, 160, 880), (5.2, 120, 560), (T, 130, 330)]
    dot = path(t, pts)
    fr = up(im)
    if t < 2.6: px = 640
    elif t < 4.6: px = 640 - 340 * ease((t - 2.8) / 1.6)
    else: px = 300 + 340 * ease((t - 4.7) / 1.1)
    lift = sum(hop(t, t0, 0.45, 60) for t0 in (2.8, 3.35, 3.9, 4.75, 5.3))
    cx, cy = px, 920 - lift
    dd = head_dir(cx, cy, (dot[0] - 10, dot[1] - 10), dead=20)
    paste_cat(fr, 'c18', dd, cx, cy)
    d2 = ImageDraw.Draw(fr)
    x, y = int(dot[0]) // 4 * 4, int(dot[1]) // 4 * 4
    d2.rectangle((x - 28, y - 12, x + 28, y + 12), fill=(110, 10, 16)); d2.rectangle((x - 12, y - 28, x + 12, y + 28), fill=(110, 10, 16))
    d2.rectangle((x - 20, y - 8, x + 20, y + 8), fill=(200, 20, 30)); d2.rectangle((x - 8, y - 20, x + 8, y + 20), fill=(200, 20, 30))
    d2.rectangle((x - 12, y - 12, x + 12, y + 12), fill=(255, 50, 60)); d2.rectangle((x - 4, y - 4, x + 4, y + 4), fill=(255, 220, 220))
    return finish(fr, 'CHASING PRICE', None)


# ------------------------------------------------------------------ 07 BUST CLOSE-UP (Stereo + refresh)
REFRESH = ["..XXXX.X", ".X....XX", "X....XXX", "X.......", "X......X", ".X....X.", "..XXXX.."]
def p07(t, T=5.0):
    im = lg(col=(14, 52, 64)); d = ImageDraw.Draw(im)
    for r in range(0, 180, 12): d.ellipse((128 - r, 230 - r, 128 + r, 230 + r), outline=(16, 58, 70))
    BTN = (176, 42, 214, 78)
    clicks = [1.0, 1.7, 2.3, 2.9, 3.5, 4.0]
    bal = ['$4.20', '$4.19', '$4.18', '$4.17', '$4.15', '$4.11', '$4.20']
    ci = sum(1 for c in clicks if t >= c)
    loading = any(c <= t < c + 0.25 for c in clicks)
    pressed = any(c <= t < c + 0.1 for c in clicks)
    cur = path(t, [(0, 400, 250), (0.8, 780, 225), (4.4, 780, 225), (T, 400, 250)])
    d.rectangle((40, 30, 220, 90), fill=BLACK); d.rectangle((42, 32, 218, 88), fill=(28, 32, 42))
    draw_text(im, 'MY WALLET', 50, 38, GREY)
    if loading: draw_text(im, '...', 50, 60, WHITE, unit=2)
    else: draw_text(im, bal[ci], 50, 54, WHITE, unit=3)
    d.rectangle(BTN, fill=BLACK); d.rectangle((BTN[0] + 1, BTN[1] + 1 + pressed, BTN[2] - 1, BTN[3] - 1), fill=(70, 78, 98))
    for j, r in enumerate(REFRESH):
        for i, ch in enumerate(r):
            if ch == 'X': d.rectangle((BTN[0] + 7 + i * 3, BTN[1] + 7 + j * 3 + pressed, BTN[0] + 9 + i * 3, BTN[1] + 9 + j * 3 + pressed), fill=WHITE)
    fr = up(im)
    row, col = (6, int(t * 8) % 6) if (1.0 <= t < 4.4) else (0, int(t * 6) % 7)
    if t > 4.4: row, col = 0, 0
    paste_atlas(fr, '02', row, col, 512, 1150 + (6 if pressed else 0), 3.8)
    return finish(fr, 'ONE MORE REFRESH', cur, pressed=pressed)


# ------------------------------------------------------------------ 08 BROWSER DM (black star cat hisses)
def p08(t, T=5.4):
    im = lg(col=(232, 234, 240)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, L, 38), fill=(52, 56, 70))
    d.rectangle((80, 4, 140, 16), fill=(232, 234, 240)); draw_text(im, 'DMS', 98, 7, (52, 56, 70))
    d.rectangle((8, 24, 248, 34), fill=(30, 32, 40)); draw_text(im, 'FREE-AIRDR0P.WTF', 14, 26, (150, 156, 170))
    # chat bubbles
    def bubble(y, txt, right=False, col=(205, 210, 222), tc=(30, 32, 40)):
        w = text_w(txt) + 12; x = 248 - w if right else 8
        d.rectangle((x, y, x + w, y + 14), fill=col); draw_text(im, txt, x + 6, y + 4, tc)
    bubble(46, 'GM SER')
    bubble(64, 'U WON FREE AIRDROP!!')
    bubble(82, 'JUST CONNECT WALLET')
    BTN = (8, 102, 118, 124)
    flash = int(t * 6) % 2
    cur = path(t, [(0, 900, 540), (1.6, 380, 490), (2.2, 260, 462), (3.6, 260, 462), (4.4, 900, 580), (T, 900, 540)])
    button(d, im, *BTN, 'CLAIM NOW', (230, 150, 20) if flash else (250, 190, 30), (140, 80, 10), hover=BTN[0] * K <= cur[0] <= BTN[2] * K and BTN[1] * K <= cur[1] <= BTN[3] * K)
    fr = up(im)
    base_x, tx = 760, 250
    if t < 1.7: px, lift, row = base_x, 0, 0
    elif t < 2.2: k = ease((t - 1.7) / 0.5); px = base_x + (tx - base_x) * k; lift = 380 * math.sin(math.pi / 2 * k); row = 4
    elif t < 3.7: px, lift, row = tx, 380, 5
    elif t < 4.3: k = ease((t - 3.7) / 0.6); px = tx + (base_x - tx) * k; lift = 380 * (1 - k); row = 4
    else: px, lift, row = base_x, 0, 0
    shake = (10 if int(t * 30) % 2 else -10) if 2.3 < t < 3.5 else 0
    col = int(t * 10) % {0: 7, 4: 5, 5: 8}[row]
    paste_atlas(fr, '17', row, col, px + shake, 930 - lift, 2.0)
    if 2.3 < t < 3.6: big_text(fr, 'HISS!', int(px + 300), int(930 - lift - 250), 10, RED)
    return finish(fr, 'NOT THAT LINK', cur)


# ------------------------------------------------------------------ 09 SPIRAL (Glitch tracks, Hypno watches)
def p09(t, T=5.0):
    im = lg(col=(10, 12, 16)); d = ImageDraw.Draw(im)
    cx0, cy0 = 128, 110; tq = int(t * 7.5) / 7.5; ph = tq * 2 * math.pi / T * 2
    prev = None
    for i in range(700):
        th = i * 0.06 - ph; rr = i * 0.26
        p = (cx0 + rr * math.cos(th), cy0 + rr * math.sin(th))
        if prev: d.line((prev, p), fill=GREEN if (i // 40) % 2 else RED, width=3)
        prev = p
    fr = up(im)
    px, py = 380, 930
    hx, hy = cat_head(px, py)
    a = -math.pi / 2 + 2 * math.pi * 2 * t / T
    r = 300
    cur = (hx + r * math.cos(a), min(820, hy + r * math.sin(a) * 0.85))
    paste_cat(fr, 'c09', head_dir(px, py, cur, dead=10), px, py)
    paste_atlas(fr, '03', 0, int(t * 5) % 7, 800, 930, 1.6)
    for j in range(3):
        aa = -2 * math.pi * t / T * 3 + j * 2 * math.pi / 3
        sprite(fr, STAR, int(hx + 150 * math.cos(aa)) // 8 * 8, int(hy - 230 + 30 * math.sin(aa)) // 8 * 8, 8)
    return finish(fr, 'CHART HYPNOSIS', cur)


# ------------------------------------------------------------------ 10 BEDROOM (sleepy 26 + laptop on the bed)
def bed_bg():
    im = lg(col=(14, 20, 40)); d = ImageDraw.Draw(im)
    d.rectangle((150, 26, 230, 96), fill=BLACK); d.rectangle((152, 28, 228, 94), fill=(6, 10, 26))
    stars(d, 8, 12, 60, (220, 220, 255))
    d.ellipse((200, 38, 216, 54), fill=(240, 236, 210))
    d.rectangle((152, 28, 228, 94), outline=(60, 50, 40)); d.line((190, 28, 190, 94), fill=(60, 50, 40))
    # bed
    d.rectangle((0, 168, L, L), fill=BLACK); d.rectangle((0, 170, L, L), fill=(40, 90, 150))
    for x in range(0, L, 16): d.line((x, 172, x + 8, L), fill=(34, 80, 136))
    d.rectangle((0, 156, 70, 172), fill=BLACK); d.rectangle((2, 158, 68, 170), fill=(220, 224, 232))  # pillow
    return im


BED = None
def p10(t, T=5.4):
    global BED
    if BED is None: BED = bed_bg()
    im = BED.copy(); d = ImageDraw.Draw(im)
    awake = 2.2 <= t < 4.6
    # laptop on the bed, screen facing us
    LX0, LY0, LX1, LY1 = 130, 120, 220, 176
    d.rectangle((LX0 - 1, LY0 - 1, LX1 + 1, LY1 + 1), fill=BLACK); d.rectangle((LX0, LY0, LX1, LY1), fill=(50, 54, 64))
    scr = Image.new('RGB', (LX1 - LX0 - 6, LY1 - LY0 - 6), CHAR)
    if awake:
        dd = ImageDraw.Draw(scr); chart_grid(scr, 8)
        for i in range(12):
            base = 40 - i * 2.4; candle(dd, 3 + i * 6, int(base + 3), int(base - 2), int(base - 4), int(base + 5), w=4)
        draw_text(scr, '+5%', 52, 2, GREEN)
    im.paste(scr, (LX0 + 3, LY0 + 3))
    d.rectangle((LX0 - 8, LY1, LX1 + 8, LY1 + 6), fill=BLACK); d.rectangle((LX0 - 7, LY1 + 1, LX1 + 7, LY1 + 5), fill=(80, 86, 100))
    if not awake:  # room dark
        im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 8)), 0.45)
    base = ((LX0 + 40) * K, (LY0 + 22) * K)
    if t < 2.2: cur = base
    elif t < 2.35: cur = (base[0] + 4, base[1])
    else: cur = path(t, [(2.35, base[0] + 4, base[1]), (3.0, 820, 520), (3.6, 580, 600), (4.4, base[0], base[1]), (T, base[0], base[1])])
    fr = up(im)
    px, py = 290, 930
    if not awake: row, col = 0, 3  # half-lidded frame
    elif t < 2.8: row, col = 5, int(t * 10) % 8  # "!" bubble
    else: row, col = 8, int(t * 8) % 6
    lift = hop(t, 2.22, 0.3, 70)
    paste_atlas(fr, '26', row, col, px, py - lift, 2.2)
    if not awake:
        for j in range(3):
            ph = (t * 0.6 + j / 3) % 1
            plain(fr, ZED, int(px + 150 + 80 * ph) // 4 * 4, int(py - 420 - 200 * ph) // 4 * 4, int(6 + 6 * ph), WHITE)
    return finish(fr, 'AFK? NEVER', cur if (awake or t < 2.2) else None)


PIECES = {
    '01_not_on_my_watch': (p01, 5.0), '02_now_were_talking': (p02, 5.0), '03_up_only': (p03, 5.2),
    '04_just_hovering': (p04, 5.0), '05_caught_the_bottom': (p05, 5.6), '06_chasing_price': (p06, 6.0),
    '07_one_more_refresh': (p07, 5.0), '08_not_that_link': (p08, 5.4), '09_chart_hypnosis': (p09, 5.0),
    '10_afk_never': (p10, 5.4),
}


def render(name, out_dir='out2'):
    fn, T = PIECES[name]
    frames = [fn(i / FPS) for i in range(int(T * FPS))]
    os.makedirs(out_dir, exist_ok=True)
    save_gif(frames, f'{out_dir}/weirdcats_v26_{name}.gif', FPS)
    return frames


if __name__ == '__main__':
    for nm in sys.argv[1:] or list(PIECES):
        fr = render(nm)
        idx = np.linspace(0, len(fr) - 1, 8).astype(int)
        sh = Image.new('RGB', (4 * 320, 2 * 320))
        for i, k in enumerate(idx):
            sh.paste(fr[k].convert('RGB').resize((320, 320), Image.LANCZOS), ((i % 4) * 320, (i // 4) * 320))
        sh.save(f'out2/sheet_{nm}.png'); print(nm, 'ok', flush=True)
