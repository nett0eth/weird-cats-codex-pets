import math, random, sys
import numpy as np
from PIL import Image, ImageDraw
from engine import *

FPS = 15


def ease(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)


def path(t, pts):
    """pts = [(time, x, y), ...] eased between keys."""
    if t <= pts[0][0]: return pts[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
        if t <= t1:
            k = ease((t - t0) / max(1e-6, t1 - t0)); return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return pts[-1][1:]


def S(sx, sy):
    """screen-logical -> master"""
    return (SX0 + sx) * K, (SY0 + sy) * K


def to_scr(mx, my):
    return mx / K - SX0, my / K - SY0


random.seed(7)
# a shared candle series (screen-logical y values; small y = high price)
def series(n, start, drift, vol, seed):
    r = random.Random(seed); out = []; p = start
    for i in range(n):
        o = p; c = p + drift + r.uniform(-vol, vol)
        hi = min(o, c) - r.randint(1, 4); lo = max(o, c) + r.randint(1, 4)
        out.append((o, c, hi, lo)); p = c
    return out


SER_CHOP = series(20, 55, -0.6, 7, 3)


def draw_chart(scr, ser, x0=6, step=7, n=None, title='$WEIRD', clip=None):
    d = ImageDraw.Draw(scr); chart_grid(scr)
    for i, (o, c, hi, lo) in enumerate(ser[:n]):
        x = x0 + i * step
        if clip and x > clip: break
        candle(d, x, int(o), int(c), int(hi), int(lo))
    if title: draw_text(scr, title, 4, 4, WHITE)


def base_frame(screen_fn, dim=0.0):
    return up(room(screen_fn, dim))


def finish(fr, cap, cur=None, pressed=False):
    if cur is not None:
        fr.alpha_composite(CUR_P if pressed else CUR, (int(cur[0]) // 2 * 2, int(cur[1]) // 2 * 2))
    fr = caption(fr, cap)
    watermark(fr)
    return fr


def inside(pt, box):
    x, y = to_scr(*pt); return box[0] <= x <= box[2] and box[1] <= y <= box[3]


PAWY = 905

# ------------------------------------------------------------------ 01
def p01(t, T=5.0):
    pid = 'c07'; px = 770
    BUY = (156, 50, 204, 66); SELL = (156, 74, 204, 90)
    cur = path(t, [(0, *S(30, 60)), (0.7, *S(80, 30)), (1.3, *S(60, 70)), (1.9, *S(130, 40)), (2.5, *S(182, 82))])
    if t > 2.5: cur = (cur[0] + (2 if int(t * 15) % 2 else -2), cur[1])
    hover = inside(cur, SELL) and t < 3.15
    flying = t >= 3.15
    if flying:
        k = (t - 3.15) / 0.7
        cur = (S(182, 82)[0] - 900 * k, S(182, 82)[1] - 500 * k + 700 * k * k * 0.3)
        if t > 3.85: cur = None
    if t > 4.3:  # new cursor drifts in from left = loop start
        cur = path(t, [(4.3, -60, S(0, 70)[1]), (T, *S(30, 60))])
    def scr(s):
        draw_chart(s, SER_CHOP, clip=140)
        d = ImageDraw.Draw(s)
        button(d, s, *BUY, 'BUY', GREEN, GREEN_D)
        button(d, s, *SELL, 'SELL', RED, RED_D, hover=hover, press=hover and t > 2.9)
    fr = base_frame(scr)
    # hop 2.85 -> 3.75
    lift = 0; hx = 0
    if 2.85 <= t <= 3.75:
        k = (t - 2.85) / 0.9; lift = 300 * math.sin(math.pi * k); hx = 40 * math.sin(math.pi * k)
    cx, cy = px + hx, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    hxh, hyh = cat_head(cx, cy)
    if cur is not None and t < 3.15: d = look(hxh, hyh, cur[0] + 8, cur[1] + 8)
    elif t < 3.9: d = 1 if t < 3.5 else 4
    else: d = 4 if (cur is None or t < 4.6) else look(hxh, hyh, cur[0] + 8, cur[1] + 8)
    if 3.1 <= t <= 3.5:
        bx, by = S(182, 82); burst(fr, bx, by, 110 + 140 * (t - 3.1) / 0.4, YEL, n=10)
    paste_cat(fr, pid, d, cx, cy)
    return finish(fr, 'NOT ON MY WATCH', cur, pressed=False)



# ------------------------------------------------------------------ pixel bits
HEART = [".XX.XX.", "XRRXRRX", "XRRRRRX", ".XRRRX.", "..XRX..", "...X..."]
DROP = ["..X..", ".XBX.", "XBBBX", "XBWBX", ".XXX."]
ZED = ["XXXXX", "...X.", "..X..", ".X...", "XXXXX"]
STAR = ["..X..", ".XYX.", "XYYYX", ".XYX.", "..X.."]
BANG = ["XX", "XX", "XX", "XX", "..", "XX"]
COLS = {'X': (0, 0, 0), 'R': (240, 56, 63), 'B': (90, 190, 255), 'W': (255, 255, 255), 'Y': YEL, 'G': GREEN}


def sprite(fr, pat, x, y, s=8, fill=None, outline=True):
    """pattern pixels; 'X' = outline black unless fill given for all."""
    d = ImageDraw.Draw(fr)
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            if ch == '.': continue
            col = fill if fill and ch != 'X' else COLS.get(ch, WHITE)
            if fill and ch == 'X' and not outline: col = fill
            d.rectangle((x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1), fill=col)


def plain(fr, pat, x, y, s, col):
    d = ImageDraw.Draw(fr)
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            if ch != '.':
                d.rectangle((x + i * s - s // 2, y + j * s - s // 2, x + i * s + s + s // 2 - 1, y + j * s + s + s // 2 - 1), fill=BLACK)
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            if ch != '.':
                d.rectangle((x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1), fill=col)


def head_dir(cx, cy, cur, dead=60):
    hx, hy = cat_head(cx, cy)
    return look(hx, hy, cur[0] + 10, cur[1] + 10, dead)


def hop(t, t0, dur, h):
    if t0 <= t <= t0 + dur:
        return h * math.sin(math.pi * (t - t0) / dur)
    return 0

# ------------------------------------------------------------------ 02
def p02(t, T=5.0):
    pid = 'c10'; px = 300
    BUY = (156, 50, 204, 66); SELL = (156, 74, 204, 90)
    cur = path(t, [(0, *S(40, 40)), (0.6, *S(110, 70)), (1.2, *S(178, 82)), (1.8, *S(178, 82)), (2.4, *S(176, 58)), (4.2, *S(176, 58)), (T, *S(40, 40))])
    onbuy = inside(cur, BUY); onsell = inside(cur, SELL)
    click = onbuy and (3.0 <= t < 3.15 or 3.5 <= t < 3.65)
    def scr(s):
        draw_chart(s, SER_CHOP, clip=140)
        d = ImageDraw.Draw(s)
        button(d, s, *BUY, 'BUY', GREEN, GREEN_D, hover=onbuy, press=click)
        button(d, s, *SELL, 'SELL', RED, RED_D, hover=onsell)
    fr = base_frame(scr)
    lift = hop(t, 2.45, 0.35, 50)
    cx, cy = px, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    awake = 2.4 <= t < 4.35
    d = head_dir(cx, cy, cur) if awake else 6
    paste_cat(fr, pid, d, cx, cy)
    if awake and t > 2.6:
        for k in range(3):
            ph = ((t - 2.6) * 0.9 + k / 3) % 1
            hx, hy = cat_head(cx, cy)
            sprite(fr, HEART, int(hx + 150 + 40 * math.sin(ph * 6 + k)) // 8 * 8, int(hy - 120 - 260 * ph) // 8 * 8, 8)
    return finish(fr, "NOW WE'RE TALKING", cur, pressed=click)

# ------------------------------------------------------------------ 03
SER_UP = series(17, 70, -0.8, 5, 11)
def p03(t, T=5.2):
    pid = 'c09'; px = 400
    lx = 6 + 17 * 7  # live candle x in screen coords
    o = 72
    if t < 2.2: top = 72 - 64 * ease(t / 2.2) ** 1.3; crash = 0
    elif t < 2.6: top = 8 + 2 * math.sin(t * 40); crash = 0
    else: top = 8; crash = ease((t - 2.6) / 0.5)
    def scr(s):
        draw_chart(s, SER_UP)
        d = ImageDraw.Draw(s)
        if crash == 0:
            candle(d, lx, o, int(top), int(top) - 3, o + 2, w=6)
            draw_text(s, '+420%', 150, 4, GREEN)
        else:
            bot = int(o + (100 - o) * crash)
            d.rectangle((lx, o - 2, lx + 5, min(96, bot)), fill=RED)
            draw_text(s, '-99%', 160, 4, RED)
    fr = base_frame(scr)
    # falling red candle chunk out of the screen
    fall = None
    if t >= 3.0:
        k = min(1, (t - 3.0) / 0.45)
        fx = (SX0 + lx) * K + (820 - (SX0 + lx) * K) * k; fy = 492 + (880 - 492) * k * k
        fall = (fx, fy, k)
    lift = hop(t, 3.45, 0.3, 40) if t > 3.4 else 0
    cx, cy = px, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    if t < 3.0: tgt = ((SX0 + lx + 3) * K, (SY0 + (top if crash == 0 else o + 30 * crash)) * K)
    elif fall and t < 4.2: tgt = (fall[0], fall[1])
    else: tgt = None
    if fall:
        d = ImageDraw.Draw(fr)
        fx, fy, k = fall
        d.rectangle((fx - 6, fy - 126, fx + 42, fy + 6), fill=BLACK)
        d.rectangle((fx, fy - 120, fx + 36, fy), fill=RED)
        d.rectangle((fx + 12, fy - 144, fx + 23, fy - 120), fill=RED)
        d.rectangle((fx, fy - 120, fx + 7, fy), fill=(255, 110, 110))
        if 3.45 <= t <= 3.75: burst(fr, fx + 18, fy - 40, 50 + 70 * (t - 3.45) / 0.3, RED, n=8)
    d = head_dir(cx, cy, tgt, dead=10) if tgt else 4
    paste_cat(fr, pid, d, cx, cy)
    return finish(fr, 'UP ONLY?', None)

# ------------------------------------------------------------------ 04
def p04(t, T=5.0):
    pid = 'c18'; px = 512
    W0, H0 = 40, 14
    CONF = (52, 60, 104, 76); CANC = (110, 60, 160, 76)
    cur = path(t, [(0, *S(150, 40)), (0.8, *S(80, 70)), (1.8, *S(84, 66)), (2.4, *S(128, 68)), (2.9, *S(124, 70)), (3.5, *S(78, 68)), (T, *S(78, 68))])
    jit = int(t * 15) % 3 - 1
    cur = (cur[0] + jit * 2, cur[1])
    oc = inside(cur, CONF); on = inside(cur, CANC)
    def scr(s):
        draw_chart(s, SER_CHOP, title='$WEIRD')
        s.paste(Image.blend(s, Image.new('RGB', s.size, (0, 0, 0)), 0.55))
        d = ImageDraw.Draw(s)
        d.rectangle((W0 - 1, H0 - 1, W0 + 133, H0 + 71), fill=BLACK)
        d.rectangle((W0, H0, W0 + 132, H0 + 70), fill=(30, 34, 44))
        d.rectangle((W0, H0, W0 + 132, H0 + 11), fill=(50, 56, 70))
        draw_text(s, 'CONFIRM SWAP', W0 + 66 - text_w('CONFIRM SWAP') // 2, H0 + 2, WHITE)
        draw_text(s, 'SELL 100% OF BAG', W0 + 66 - text_w('SELL 100% OF BAG') // 2, H0 + 22, RED)
        button(d, s, *CONF, 'CONFIRM', GREEN, GREEN_D, hover=oc)
        button(d, s, *CANC, 'CANCEL', (110, 116, 130), (70, 74, 84), hover=on)
    fr = base_frame(scr)
    shadow(fr, px, PAWY)
    d = head_dir(px, PAWY, cur)
    # tiny tension shake when hovering confirm
    sx = (2 if int(t * 30) % 2 else -2) if oc and t > 3.6 else 0
    paste_cat(fr, pid, d, px + sx, PAWY)
    hx, hy = cat_head(px, PAWY)
    nd = 1 + int(min(t, 4.4) / 1.2)
    for k in range(nd):
        ph = ((t * 0.8) + k * 0.37) % 1
        x = hx + (-210 if k % 2 else 190) + (k // 2) * 24
        sprite(fr, DROP, int(x) // 8 * 8, int(hy - 150 + 160 * ph) // 8 * 8, 8)
    return finish(fr, 'JUST HOVERING', cur)

# ------------------------------------------------------------------ 05
SER_DOWN = series(22, 20, 3.2, 4, 5)
def p05(t, T=5.2):
    pid = 'c07'; px = 330
    n = len(SER_DOWN)
    def cpos(i):
        o, c, hi, lo = SER_DOWN[i]; return S(6 + i * 7 + 2, lo + 3)
    upk = ease((t - 3.4) / 0.8) if t > 3.4 else 0
    # cursor rides the candles down, 0 -> 2.6s
    if t < 2.6:
        i = min(n - 1, int(t / 2.6 * n)); f = t / 2.6 * n - i
        a = cpos(i); b = cpos(min(n - 1, i + 1)); cur = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    else:
        cur = cpos(n - 1)
    caught = t >= 3.0
    def scr(s):
        draw_chart(s, SER_DOWN)
        d = ImageDraw.Draw(s)
        if upk > 0:
            x = 6 + n * 7; o = SER_DOWN[-1][3]
            candle(d, x, int(o), int(o - 70 * upk), int(o - 70 * upk) - 2, int(o) + 2, w=6)
            draw_text(s, 'BOTTOM IN', 140, 4, GREEN)
    fr = base_frame(scr)
    # pounce 2.55 -> 3.45 to the cursor
    tx, ty = cpos(n - 1)
    lift = 0; hx = 0
    if 2.55 <= t <= 3.45:
        k = (t - 2.55) / 0.9; lift = 420 * math.sin(math.pi * k); hx = (tx - 60 - px) * math.sin(math.pi * k)
    elif t > 3.45 and t < 4.0:
        hx = 0
    cx, cy = px + hx, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    if 2.85 <= t <= 3.3: burst(fr, tx + 10, ty + 10, 100 + 160 * (t - 2.85) / 0.45, YEL, n=10)
    if t < 2.85: d = head_dir(cx, cy, cur)
    elif t < 3.5: d = 4
    else: d = head_dir(cx, cy, S(6 + n * 7 + 3, SER_DOWN[-1][3] - 70 * upk), dead=10)
    paste_cat(fr, pid, d, cx, cy)
    return finish(fr, 'CAUGHT THE BOTTOM', cur if t < 2.85 or t > 4.6 else None)

# ------------------------------------------------------------------ 06
def p06(t, T=6.0):
    pid = 'c18'
    # dot path: screen zigzag down (0-2.2), drop to desk right (2.2-2.6), run left on desk (2.6-4.4), jump back to screen (4.4-6)
    pts = [(0, *S(10, 20)), (0.5, *S(50, 34)), (0.8, *S(70, 26)), (1.3, *S(110, 54)), (1.6, *S(130, 46)), (2.2, *S(200, 92)),
           (2.6, 900, 860), (3.5, 560, 870), (4.4, 160, 860), (5.2, *S(-10, 40)), (T, *S(10, 20))]
    dot = path(t, pts)
    trail = [path(tt, pts) for tt in np.linspace(max(0, t - 1.2), t, 14)] if t < 2.3 else []
    def scr(s):
        chart_grid(s); draw_text(s, '$WEIRD', 4, 4, WHITE)
        d = ImageDraw.Draw(s)
        pts_s = [to_scr(*p) for p in [path(tt, pts) for tt in np.linspace(0, min(t, 2.2), 40)]]
        for a, b in zip(pts_s, pts_s[1:]):
            d.line((a[0], a[1], b[0], b[1]), fill=RED, width=2)
        if t > 1.4: draw_text(s, '-69%', 168, 4, RED)
    fr = base_frame(scr)
    # cat x follows dot with lag via small hops when dot is on desk
    if t < 2.6: px = 640
    elif t < 4.6: px = 640 - 340 * ease((t - 2.8) / 1.6)
    else: px = 300 + 340 * ease((t - 4.7) / 1.1)
    lift = 0
    for t0 in (2.8, 3.35, 3.9, 4.75, 5.3):
        lift += hop(t, t0, 0.45, 60)
    cx, cy = px, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    d = head_dir(cx, cy, (dot[0] - 10, dot[1] - 10), dead=20)
    paste_cat(fr, pid, d, cx, cy)
    # laser dot (red glow, 8px grid)
    dd = ImageDraw.Draw(fr)
    x, y = int(dot[0]) // 4 * 4, int(dot[1]) // 4 * 4
    dd.rectangle((x - 28, y - 12, x + 28, y + 12), fill=(110, 10, 16)); dd.rectangle((x - 12, y - 28, x + 12, y + 28), fill=(110, 10, 16))
    dd.rectangle((x - 20, y - 8, x + 20, y + 8), fill=(200, 20, 30)); dd.rectangle((x - 8, y - 20, x + 8, y + 20), fill=(200, 20, 30))
    dd.rectangle((x - 12, y - 12, x + 12, y + 12), fill=(255, 50, 60)); dd.rectangle((x - 4, y - 4, x + 4, y + 4), fill=(255, 220, 220))
    return finish(fr, 'CHASING PRICE', None)

# ------------------------------------------------------------------ 07
REFRESH = ["..XXXX.X", ".X....XX", "X....XXX", "X.......", "X......X", ".X....X.", "..XXXX.."]
def p07(t, T=5.0):
    pid = 'c10'; px = 260
    BTN = (150, 40, 184, 70)
    clicks = [1.3, 2.1, 2.8, 3.5, 4.1]
    bal = ['$4.20', '$4.19', '$4.18', '$4.18', '$4.17', '$4.20']
    ci = sum(1 for c in clicks if t >= c)
    loading = any(c <= t < c + 0.25 for c in clicks)
    pressed = any(c <= t < c + 0.1 for c in clicks)
    cur = path(t, [(0, *S(60, 60)), (0.6, *S(80, 52)), (1.2, *S(166, 56)), (4.4, *S(166, 56)), (T, *S(60, 60))])
    def scr(s):
        d = ImageDraw.Draw(s); chart_grid(s, 16)
        d.rectangle((20, 10, 192, 86), fill=BLACK); d.rectangle((21, 11, 191, 85), fill=(26, 30, 40))
        draw_text(s, 'MY WALLET', 28, 16, GREY)
        if loading: draw_text(s, '...', 28, 46, WHITE, unit=2)
        else: draw_text(s, bal[ci], 28, 40, WHITE, unit=3)
        d.rectangle(BTN, fill=BLACK); d.rectangle((BTN[0] + 1, BTN[1] + 1 + pressed, BTN[2] - 1, BTN[3] - 1), fill=(60, 66, 84) if not inside(cur, BTN) else (90, 98, 120))
        for j, r in enumerate(REFRESH):
            for i, ch in enumerate(r):
                if ch == 'X': d.rectangle((BTN[0] + 6 + i * 3, BTN[1] + 5 + j * 3 + pressed, BTN[0] + 8 + i * 3, BTN[1] + 7 + j * 3 + pressed), fill=WHITE)
    fr = base_frame(scr)
    bob = 8 if pressed else 0
    shadow(fr, px, PAWY)
    d = head_dir(px, PAWY, cur) if not loading else head_dir(px, PAWY, S(60, 50))
    paste_cat(fr, pid, d, px, PAWY + bob)
    return finish(fr, 'ONE MORE REFRESH', cur, pressed=pressed)

# ------------------------------------------------------------------ 08
def p08(t, T=5.4):
    pid = 'c07'; base_x = 260
    BTN = (60, 52, 160, 74)
    cur = path(t, [(0, *S(4, 90)), (1.6, *S(60, 70)), (2.2, *S(84, 66)), (3.6, *S(84, 66)), (4.4, *S(10, 92)), (T, *S(4, 90))])
    flash = int(t * 6) % 2
    def scr(s):
        chart_grid(s)
        d = ImageDraw.Draw(s)
        d.rectangle((30, 8, 190, 86), fill=BLACK); d.rectangle((31, 9, 189, 85), fill=(40, 22, 10))
        draw_text(s, 'YOU WON!!', 110 - text_w('YOU WON!!', 2) // 2, 16, YEL if flash else WHITE, unit=2)
        draw_text(s, 'FREE AIRDROP', 110 - text_w('FREE AIRDROP') // 2, 36, WHITE)
        button(d, s, *BTN, 'CLAIM NOW', (230, 150, 20) if flash else (250, 190, 30), (140, 80, 10), hover=inside(cur, BTN))
    fr = base_frame(scr)
    # cat runs + hops in front of the button 1.7 -> 2.2, stays up (blocking) until 3.7, drops 3.7 -> 4.1
    tx = S(110, 0)[0]
    if t < 1.7: px, lift = base_x, 0
    elif t < 2.2: k = ease((t - 1.7) / 0.5); px = base_x + (tx - base_x) * k; lift = 330 * math.sin(math.pi / 2 * k)
    elif t < 3.7: px, lift = tx, 330 + 6 * math.sin(t * 20)
    elif t < 4.3: k = ease((t - 3.7) / 0.6); px = tx + (base_x - tx) * k; lift = 330 * (1 - k)
    else: px, lift = base_x, 0
    shake = (10 if int(t * 30) % 2 else -10) if 2.3 < t < 3.5 else 0
    cx, cy = px + shake, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    d = head_dir(cx, cy, cur, dead=30)
    paste_cat(fr, pid, d, cx, cy)
    if 2.3 < t < 3.6:
        hx, hy = cat_head(cx, cy)
        big_text(fr, 'HISS!', int(hx - 300), int(hy - 40), 10, RED)
    return finish(fr, 'NOT THAT LINK', cur)

# ------------------------------------------------------------------ 09
def p09(t, T=5.0):
    pid = 'c09'; px = 512
    hx, hy = cat_head(px, PAWY)
    # cursor orbits the head (2 turns), radius breathes
    a = -math.pi / 2 + 2 * math.pi * 2 * t / T
    r = 330 + 40 * math.sin(2 * math.pi * t / T)
    cur = (hx + r * math.cos(a), min(850, hy + r * math.sin(a) * 0.85))
    def scr(s):
        d = ImageDraw.Draw(s); chart_grid(s)
        cx0, cy0 = s.width // 2, s.height // 2
        ph = t * 3
        prev = None
        for i in range(260):
            th = i * 0.12 + ph; rr = i * 0.22
            p = (cx0 + rr * math.cos(th) * 1.6, cy0 + rr * math.sin(th))
            if prev: d.line((prev, p), fill=GREEN if (i // 20) % 2 else RED)
            prev = p
    fr = base_frame(scr)
    shadow(fr, px, PAWY)
    d = head_dir(px, PAWY, cur, dead=10)
    paste_cat(fr, pid, d, px, PAWY)
    for k in range(3):
        aa = -2 * math.pi * t / T * 3 + k * 2 * math.pi / 3
        sprite(fr, STAR, int(hx + 150 * math.cos(aa)) // 8 * 8, int(hy - 230 + 30 * math.sin(aa)) // 8 * 8, 8)
    return finish(fr, 'CHART HYPNOSIS', cur)

# ------------------------------------------------------------------ 10
def p10(t, T=5.4):
    pid = 'c10'; px = 330
    awake = 2.2 <= t < 4.6
    base = S(110, 60)
    if t < 2.2: cur = base
    elif t < 2.35: cur = (base[0] + 4, base[1])
    else: cur = path(t, [(2.35, base[0] + 4, base[1]), (3.0, *S(180, 30)), (3.6, *S(40, 80)), (4.4, *S(110, 60)), (T, *S(110, 60))])
    dim = 0.0 if awake else (0.75 if t < 2.2 else min(0.75, (t - 4.6) / 0.5 * 0.75))
    def scr(s):
        draw_chart(s, SER_UP)
        if not awake:
            pass
    fr = base_frame(scr, dim=dim)
    lift = hop(t, 2.22, 0.3, 60)
    cx, cy = px, PAWY - lift
    shadow(fr, px, PAWY, lift=lift)
    d = head_dir(cx, cy, cur) if awake else 7
    paste_cat(fr, pid, d, cx, cy)
    hx, hy = cat_head(cx, cy)
    if not awake:
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            plain(fr, ZED, int(hx + 190 + 80 * ph) // 4 * 4, int(hy - 120 - 220 * ph) // 4 * 4, int(6 + 6 * ph), WHITE)
    if 2.2 <= t < 3.0:
        sprite(fr, BANG, int(hx + 160) // 8 * 8, int(hy - 280) // 8 * 8, 14, fill=YEL)
    return finish(fr, 'AFK? NEVER', cur if awake else (cur if t < 2.2 else None))


PIECES = {
    '01_not_on_my_watch': (p01, 5.0), '02_now_were_talking': (p02, 5.0), '03_up_only': (p03, 5.2),
    '04_just_hovering': (p04, 5.0), '05_caught_the_bottom': (p05, 5.2), '06_chasing_price': (p06, 6.0),
    '07_one_more_refresh': (p07, 5.0), '08_not_that_link': (p08, 5.4), '09_chart_hypnosis': (p09, 5.0),
    '10_afk_never': (p10, 5.4),
}


def render(name, out_dir='out'):
    fn, T = PIECES[name]
    n = int(T * FPS)
    frames = [fn(i / FPS) for i in range(n)]
    import os; os.makedirs(out_dir, exist_ok=True)
    save_gif(frames, f'{out_dir}/weirdcats_v26_{name}.gif', FPS)
    return frames


if __name__ == '__main__':
    names = sys.argv[1:] or list(PIECES)
    for nm in names:
        fr = render(nm)
        idx = np.linspace(0, len(fr) - 1, 8).astype(int)
        sh = Image.new('RGB', (4 * 320, 2 * 320))
        for i, k in enumerate(idx):
            sh.paste(fr[k].convert('RGB').resize((320, 320), Image.LANCZOS), ((i % 4) * 320, (i // 4) * 320))
        sh.save(f'out/sheet_{nm}.png')
        print(nm, 'ok', flush=True)
