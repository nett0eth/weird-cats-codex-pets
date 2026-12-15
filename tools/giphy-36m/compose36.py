# 36M+ GIPHY views GIF "ALL ON 36" (roulette).
# Charcoal casino corner: a felt table with a roulette wheel, a little LED board on the wall.
# Cat 10 (left) hops and flicks the ball in: the wheel spins, the board shuffles numbers. The ball lands on 0 (green):
# the house wins, cats panic. Cat 13 (right) hops and smacks the table: the ball pops into the air and drops into 36.
# Board flashes 36, a big gold casino chip 36M+ / GIPHY rises out of the wheel. Milestone-standard title 36M+ +
# VIEWS ON GIPHY, confetti, cats party. Chip sinks back, board resets, wheel spins down: loop.
# Reuses the 33M pipeline (title, caption, atlas pets, watermark, confetti, depurple, encode).
import math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../giphy-33m')
import compose33 as c3
from compose33 import (W, FPS, U, S, BG, FLOOR, FLOOR2, NAVY, NAVY2, YEL, GOLD, ORG, RED, WHT, LIME, TEAL, BLUE,
                       glyphs, cell, anim, put_pet, confetti, spark, squash, depurple, encode, contact, MARK, CAPI)
N = 144
c3.F.update({
'2': ['.####.', '##..##', '....##', '...##.', '..##..', '.##...', '######'],
'4': ['...##.', '..###.', '.#.##.', '#..##.', '######', '...##.', '...##.'],
'5': ['######', '##....', '#####.', '....##', '....##', '##..##', '.####.'],
'7': ['######', '....##', '...##.', '..##..', '.##...', '.##...', '.##...'],
'8': ['.####.', '##..##', '##..##', '.####.', '##..##', '##..##', '.####.'],
'9': ['.####.', '##..##', '##..##', '.#####', '....##', '##..##', '.####.'],
'-': ['......', '......', '......', '######', '......', '......', '......'],
'!': ['##', '##', '##', '##', '##', '..', '##'],
})
TITLE = c3.title('36M+', 25)
c3.TITLE = TITLE; c3.NSTRIP = math.ceil(TITLE.width / c3.STRIP)
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
NSTRIP = c3.NSTRIP

# ---------------- timeline ----------------
HOP_A = (3, 15); FLICK = 9                        # cat 10 flicks the ball in
DROP = (42, 50)                                   # ball spirals into 0
HOP_B = (58, 70); SMACK = 64                      # cat 13 smacks the table
POP = (64, 74)                                    # ball flies 0 -> 36
REVEAL = 76; RISE = (76, 86)
TITLE0 = 79; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = 124
SINK = (124, 132); END = (128, 142)
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
REDS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
NP = len(ORDER); I36 = ORDER.index(36)
def wspeed(t):                                    # wheel deg / frame
    if t < FLICK: return 0
    if t < 16: return 12 * seg(t, FLICK, 16)
    if t < END[0]: return 12 - 7 * seg(t, 16, 60)
    return 5 * (1 - seg(t, END[0], END[1] - 1))
WANG = np.cumsum([0] + [wspeed(t) for t in range(N + 1)])
def bspeed(t): return -30 + 22 * seg(t, FLICK, DROP[0])   # ball counter-orbits, slowing
BANG_ = np.cumsum([0] + [bspeed(t) if t >= FLICK else 0 for t in range(N + 1)])
def pocket_ang(i, t): return WANG[t] + (i + .5) * 360 / NP

# ---------------- room (art px) ----------------
WC = (128, 170); RX, RY = 46, 15                   # wheel center / radii (art)
BOARD = (98, 92, 158, 122)
def room():
    im = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(im)
    for y in range(0, 206, 10):
        off = 0 if (y // 10) % 2 == 0 else 10
        for x in range(-20, S, 20): d.rectangle((x + off, y, x + off + 18, y + 8), fill=(19, 22, 30))
    d.rectangle((0, 206, S, S), fill=FLOOR)
    for y in (214, 226, 242): d.line((0, y, S, y), fill=FLOOR2)
    d.rectangle((0, 204, S, 206), fill=NAVY2)
    # wall board
    x0, y0, x1, y1 = BOARD
    d.rectangle((x0 + 3, y0 + 3, x1 + 3, y1 + 3), fill=(8, 9, 12))
    d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill=(84, 58, 40)); d.rectangle((x0 - 3, y0 - 3, x1 + 3, y0 - 2), fill=(104, 74, 50))
    d.rectangle(BOARD, fill=(8, 9, 12))
    for x in range(x0 + 2, x1 - 1, 4):            # bulbs
        d.point((x, y0 - 2), fill=(120, 96, 40)); d.point((x, y1 + 2), fill=(120, 96, 40))
    # table: felt top (front view, slight perspective) + wooden rail + front panel
    W1, W2, W3 = (84, 58, 40), (62, 42, 30), (104, 74, 50)
    d.rectangle((58 + 3, 150 + 2, 198 + 3, 207), fill=(8, 9, 12))
    d.polygon([(70, 150), (186, 150), (198, 186), (58, 186)], fill=(20, 92, 54))
    d.polygon([(70, 150), (186, 150), (187, 152), (69, 152)], fill=(36, 120, 74))
    d.line((70, 150, 58, 186), fill=W1, width=2); d.line((186, 150, 198, 186), fill=W1, width=2)
    d.rectangle((68, 148, 188, 150), fill=W3)
    d.rectangle((56, 186, 200, 190), fill=W1); d.rectangle((56, 186, 200, 186), fill=W3)
    d.rectangle((60, 191, 196, 204), fill=W2)
    for x in (62, 190): d.rectangle((x, 191, x + 3, 206), fill=(40, 28, 20))
    # bowl of the wheel
    cx, cy = WC
    d.ellipse((cx - RX - 7, cy - RY - 4, cx + RX + 7, cy + RY + 6), fill=(8, 9, 12))
    d.ellipse((cx - RX - 6, cy - RY - 4, cx + RX + 6, cy + RY + 4), fill=W1)
    d.ellipse((cx - RX - 4, cy - RY - 3, cx + RX + 4, cy + RY + 3), fill=(40, 28, 20))
    return im.resize((W, W), Image.NEAREST).convert('RGBA')
ROOM = room()

def wheel_layer(t, hi=0):
    L = Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); q = 2   # 2x art for smoother wedges
    cx, cy = WC[0] * q, WC[1] * q
    def P(a, r): return (cx + math.cos(math.radians(a)) * r * RX * q, cy + math.sin(math.radians(a)) * r * RY * q)
    for k, n in enumerate(ORDER):
        a0 = WANG[t] + k * 360 / NP; a1 = a0 + 360 / NP
        col = (16, 160, 70) if n == 0 else ((210, 34, 38) if n in REDS else (16, 16, 20))
        if n == 36 and hi: col = tuple(int(c + (g - c) * hi) for c, g in zip(col, GOLD))
        d.polygon([P(a0, 1), P(a1, 1), P(a1, .62), P(a0, .62)], fill=col)
        d.line([P(a0, 1), P(a0, .62)], fill=(200, 170, 90), width=1)
    d.ellipse((cx - RX * q * .62, cy - RY * q * .62, cx + RX * q * .62, cy + RY * q * .62), fill=(104, 74, 50))
    d.ellipse((cx - RX * q * .45, cy - RY * q * .45, cx + RX * q * .45, cy + RY * q * .45), fill=(84, 58, 40))
    a = math.radians(WANG[t] * 1.0)
    for k in range(4):                             # turret cross
        b = a + k * math.pi / 2
        d.line((cx, cy - 6, cx + math.cos(b) * RX * q * .4, cy - 6 + math.sin(b) * RY * q * .4), fill=(220, 190, 100), width=3)
    d.rectangle((cx - 3, cy - 14, cx + 3, cy - 2), fill=(240, 210, 120))
    d.ellipse((cx - RX * q, cy - RY * q, cx + RX * q, cy + RY * q), outline=(200, 170, 90), width=2)
    return L.resize((W, W), Image.NEAREST)

def ball_pos(t):
    """art coords (x, y) of the ball, or None"""
    cx, cy = WC
    if t < FLICK: return None
    def on(a, r, lift=0): return (cx + math.cos(math.radians(a)) * r * RX, cy + math.sin(math.radians(a)) * r * RY - lift)
    if t < DROP[0]: return on(BANG_[t], 1.12)
    if t < DROP[1]:
        k = ease_io(seg(t, *DROP)); a = BANG_[DROP[0]] + (bspeed(DROP[0]) * (t - DROP[0])) * (1 - k)
        tgt = pocket_ang(0, t); a0 = BANG_[DROP[0]] + bspeed(DROP[0]) * (t - DROP[0])
        # unwrap target near the orbit angle
        while tgt - a0 > 180: tgt -= 360
        while tgt - a0 < -180: tgt += 360
        hopk = abs(math.sin(k * math.pi * 3)) * (1 - k) * 4
        return on(a0 + (tgt - a0) * k, 1.12 - .31 * k, hopk)
    if t < POP[0]: return on(pocket_ang(0, t), .81)
    if t < POP[1]:
        k = seg(t, *POP); p0 = on(pocket_ang(0, t), .81); p1 = on(pocket_ang(I36, t), .81)
        return (p0[0] + (p1[0] - p0[0]) * ease_io(k), p0[1] + (p1[1] - p0[1]) * ease_io(k) - math.sin(k * math.pi) * 52)
    if t < END[1] + 2: return on(pocket_ang(I36, t), .81)
    return on(pocket_ang(I36, t), .81)
def draw_ball(fr, t):
    p = ball_pos(t)
    if p is None: return
    x, y = p[0] * U, p[1] * U; d = ImageDraw.Draw(fr)
    if POP[0] <= t < POP[1]:                       # shadow on the wheel while airborne
        sx, sy = ball_pos(t)[0] * U, (WC[1]) * U
        d.ellipse((sx - 10, sy - 4, sx + 10, sy + 4), fill=(0, 0, 0, 120))
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(8, 8, 12)); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(240, 240, 236))
    d.rectangle((x - 4, y - 5, x - 1, y - 2), fill=WHT)

# ---------------- board ----------------
def board(fr, t):
    x0, y0, x1, y1 = [q * U for q in BOARD]; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d = ImageDraw.Draw(fr)
    if t < FLICK or t >= SINK[1]: txt, col = '--', (90, 60, 20)
    elif t < DROP[1]: txt, col = str(ORDER[(t * 7) % NP]), ((210, 34, 38) if (t // 2) % 2 else (230, 230, 230))
    elif t < POP[1]: txt, col = '0', ((40, 220, 100) if (t // 2) % 2 else (10, 120, 50))
    else: txt, col = '36', (GOLD if (t // 2) % 2 else (255, 80, 60))
    g = glyphs(txt, 6, col)
    fr.alpha_composite(g, (cx - g.width // 2, cy - g.height // 2))
    on = t >= POP[1] and t < SINK[1]
    for i, x in enumerate(range(x0 + 8, x1 - 4, 16)):   # chasing bulbs
        lit = on and (i + t) % 3 == 0
        for y in (y0 - 8, y1 + 8):
            d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(YEL if lit else (120, 96, 40)))

# ---------------- gold chip ----------------
G36 = glyphs('36M+', 7, (60, 34, 6)); GGI = glyphs('GIPHY', 4, (60, 34, 6))
def chip(t):
    R = 170; im = Image.new('RGBA', (2 * R + 8, 2 * R + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R + 4
    d.ellipse((c - R - 4, c - R - 4, c + R + 4, c + R + 4), fill=(40, 22, 6))
    d.ellipse((c - R, c - R, c + R, c + R), fill=GOLD)
    for k in range(8):                              # edge inserts
        a0 = k * 45 + (t * 6) % 45
        d.pieslice((c - R, c - R, c + R, c + R), a0, a0 + 18, fill=WHT)
    d.ellipse((c - R + 22, c - R + 22, c + R - 22, c + R - 22), fill=(255, 220, 90))
    d.ellipse((c - R + 30, c - R + 30, c + R - 30, c + R - 30), outline=(200, 140, 20), width=4)
    d.ellipse((c - R + 36, c - R + 36, c + R - 36, c + R - 36), fill=GOLD)
    im.alpha_composite(G36, (c - G36.width // 2, c - G36.height // 2 - 26))
    im.alpha_composite(GGI, (c - GGI.width // 2, c + 34))
    sx = ((t - REVEAL) * 14) % 360 - 60                # glint
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon([(sx, 0), (sx + 26, 0), (sx - 40, 2 * R), (sx - 66, 2 * R)], fill=(255, 255, 240, 80))
    al0 = im.getchannel('A'); im.alpha_composite(gl); im.putalpha(al0)
    al = Image.new('L', im.size, 0); ImageDraw.Draw(al).ellipse((0, 0, 2 * R + 7, 2 * R + 7), fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')), np.asarray(al))))
    return im
def chip_state(t):
    if t < RISE[0] or t >= SINK[1]: return None
    if t < RISE[1]: k = ease(seg(t, *RISE))
    elif t < SINK[0]: k = 1
    else: k = 1 - ease_io(seg(t, *SINK))
    s = .1 + .9 * k; y = WC[1] * U - 30 - (WC[1] * U - 30 - 520) * k + 6 * math.sin(t / 3) * (k == 1)
    wob = abs(math.cos((t - REVEAL) / 5)) * .12 + .88 if k == 1 else 1   # coin wobble
    return s, wob, y
def glow(a, cy):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = 512
    for k in range(10, 0, -1):
        rr = 260 * k / 10; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=GOLD + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(18))

# ---------------- cats ----------------
IDLE = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
WIN = [(8, c) for c in range(6)]
def hop(t, a, b, hgt): return math.sin((t - a) / (b - a) * math.pi) * hgt if a <= t < b else 0
def mood(t, ph):
    if t < FLICK or t >= END[1]: return anim(IDLE, t, 3), 3 * (1 + math.sin((t + ph) / 4)), 0, 0
    if t < DROP[1]:                                  # watching the ball: lean with it
        bp = ball_pos(t); lean = (bp[0] - WC[0]) / RX if bp else 0
        return anim([(6, c) for c in range(6)], t, 3), 6 + 4 * math.sin((t + ph) / 3), 18 * lean, 0
    if t < SMACK:                                    # landed on 0: panic
        return anim([(5, c) for c in range(8)], t, 2), 6 + 6 * abs(math.sin(t * 1.9)), 5 * math.sin(t * 2.7), -.05
    if t < REVEAL: return anim([(5, c) for c in range(8)], t, 2), 14, 0, -.06
    if t < SINK[1]:                                  # party
        q = ((t - REVEAL + ph) % 8) / 8
        return anim(WIN, t, 2), 64 * math.sin(q * math.pi), 22 * math.sin((t + ph) / 16 * 2 * math.pi), (.12 if q < .14 else (-.08 if q < .5 else 0))
    q = ((t + ph) % 6) / 6; return anim(IDLE, t, 3), 12 * math.sin(q * math.pi) * (1 - seg(t, SINK[1], END[1])), 0, 0
def cat10(t):                                        # left: flicks the ball in
    rc, up, sx, sq = mood(t, 0)
    if HOP_A[0] <= t < HOP_A[1]:
        k = (t - HOP_A[0]) / (HOP_A[1] - HOP_A[0]); up, sx = hop(t, *HOP_A, 120), 110 * math.sin(k * math.pi)
        sq = -.12 if t - HOP_A[0] < 4 else (.12 if HOP_A[1] - t < 2 else 0); rc = anim([(4, c) for c in range(5)], t, 2)
    return squash(cell('10', *rc), sq), 150 + sx, 1000 - up
def cat13(t):                                        # right: smacks the table
    rc, up, sx, sq = mood(t, 3)
    if HOP_B[0] <= t < HOP_B[1]:
        k = (t - HOP_B[0]) / (HOP_B[1] - HOP_B[0]); up, sx = hop(t, *HOP_B, 150), -120 * math.sin(k * math.pi)
        sq = -.12 if t - HOP_B[0] < 4 else (.14 if abs(t - SMACK) < 2 else 0); rc = anim([(4, c) for c in range(5)], t, 2)
    return squash(cell('13', *rc), sq), 874 + sx, 1000 - up

def bang(fr, x, y):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - 6, y - 6, x + 18, y + 62), fill=(8, 8, 12)); d.rectangle((x, y, x + 12, y + 36), fill=YEL); d.rectangle((x, y + 44, x + 12, y + 56), fill=YEL)
def burst(fr, c, r0, r1, col=WHT, n=8, ph=0):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i * 2 * math.pi / n + ph; d.line((c[0] + math.cos(a) * r0, c[1] + math.sin(a) * r0, c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1), fill=col, width=6)

# ---------------- render ----------------
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=p['x'], y=p['y']) for j, p in enumerate(c3.SPK_T)]
CHIP = {}
def render(t):
    fr = ROOM.copy()
    board(fr, t)
    cs = chip_state(t)
    if cs: fr.alpha_composite(glow(min(1, cs[0]) * (.85 + .15 * math.sin(t / 2)), int(cs[2])))
    hi = 0 if t < POP[1] else (1 if t < SINK[1] else 0) * (.5 + .5 * ((t // 2) % 2))
    wl = wheel_layer(t, hi)
    if JAM := (SMACK <= t < SMACK + 4):
        wl = Image.fromarray(np.roll(np.asarray(wl), (-14, -8, 4, 0)[t - SMACK], 0))
    fr.alpha_composite(wl)
    draw_ball(fr, t)
    if 0 <= t - FLICK < 4: burst(fr, (WC[0] * U - RX * U, WC[1] * U), 20, 44, YEL, 6, t)
    if 0 <= t - DROP[1] < 4: burst(fr, (int(ball_pos(t)[0] * U), int(ball_pos(t)[1] * U)), 16, 40, (40, 220, 100), 8, t)
    if 0 <= t - SMACK < 4: burst(fr, (WC[0] * U + RX * U + 40, (WC[1] - 8) * U), 50, 90, WHT, 10, t * .3)
    if 0 <= t - POP[1] < 4: burst(fr, (int(ball_pos(t)[0] * U), int(ball_pos(t)[1] * U)), 18, 50, GOLD, 8, t)
    for f in (cat10, cat13):
        sp, x, feet = f(t); put_pet(fr, sp, x, feet)
    if cs:
        s, wob, y = cs; key = t % 30
        ch = chip(t); w2 = max(2, round(ch.width * s * wob)); h2 = max(2, round(ch.height * s))
        ch = ch.resize((w2, h2), Image.NEAREST if s > .9 else Image.BILINEAR)
        fr.alpha_composite(ch, (512 - w2 // 2, int(y) - h2 // 2))
    if REVEAL <= t < SINK[1]:
        for i in range(8):
            ph = (t - REVEAL + i * 3) % 10
            sx = [300, 724][i % 2]; sy = 420 + (i // 2) * 70
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
    if DROP[1] + 2 <= t < SMACK + 2 and (t // 2) % 2 == 0: bang(fr, 150 - 6, 520); bang(fr, 874 - 6, 520)
    if REVEAL <= t < SINK[1] + 6: confetti(fr, t - REVEAL)
    if TITLE0 <= t < TITLE_OUT: c3.title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: c3.title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - FLICK < 3: sh = ((0, 5), (2, -2), (0, 1))[t - FLICK]
    if 0 <= t - DROP[1] < 4: sh = ((0, 8), (5, -4), (-3, 2), (1, 0))[t - DROP[1]]
    if 0 <= t - SMACK < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - SMACK]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {SMACK: .3, SMACK + 1: .12, POP[1]: .35, POP[1] + 1: .12, REVEAL + 2: .3, REVEAL + 3: .1, TITLE_DONE: .4, TITLE_DONE + 1: .18, TITLE_DONE + 2: .06}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

if __name__ == '__main__':
    os.makedirs(HERE + '/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact([int(x) for x in sys.argv[2].split(',')], HERE + '/out/contact.png', render); sys.exit()
    out = HERE + '/frames'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, HERE + '/out/weirdcats-36m-roulette-1024.gif', 1024, 128)
    encode(out, HERE + '/out/weirdcats-36m-roulette-x.gif', 720, 96)
    contact([0, 8, 12, 24, 40, 46, 52, 60, 64, 68, 74, 80, 92, 110, 128, 138], HERE + '/out/weirdcats-36m-roulette-contact.png', lambda f: Image.open(f'{out}/{f:03d}.png'))
    for f in sorted(os.listdir(HERE + '/out')):
        if f.endswith('.gif'): print(f, round(os.path.getsize(HERE + '/out/' + f) / 1e6, 2), 'MB')
