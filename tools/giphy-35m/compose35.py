# 35M+ GIPHY views GIF "NOW SHOWING: 35MM" (film projector).
# Charcoal room, a pull-down screen on the wall, a reel-to-reel film projector in front of it.
# Cat 06 (left) hops and flips the projector on: reels spin, the beam flickers, the screen plays a film countdown
# leader 3, 2, 1... then the film JAMS on "1": the frame shakes and a burn hole melts through. Cat 23 (right) hops and
# smacks the projector: flash, reels whirl, and the screen shows a gold 35mm film frame 35M+ / GIPHY.
# Milestone-standard title 35M+ + VIEWS ON GIPHY, confetti, cats party. Then the film runs out, the screen flickers
# white and goes dark, reels spin down: loop.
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
'5': ['######', '##....', '#####.', '....##', '....##', '##..##', '.####.'],
'!': ['##', '##', '##', '##', '##', '..', '##'],
})
TITLE = c3.title('35M+', 25)
c3.TITLE = TITLE; c3.NSTRIP = math.ceil(TITLE.width / c3.STRIP)
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
NSTRIP = c3.NSTRIP

# ---------------- timeline ----------------
HOP_A = (3, 15); SWITCH = 9                       # cat 06 flips the projector on
LEAD = (16, 52)                                   # countdown 3 / 2 / 1, 12 f each
JAM = (52, 68)                                    # film stuck, burn hole
HOP_B = (60, 72); SMACK = 66                      # cat 23 smacks the projector
REVEAL = 70
TITLE0 = 73; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = 122
END = (126, 140)                                  # film runs out, screen goes dark
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def ease_io(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def speed(t):
    if t < SWITCH: return 0
    if t < LEAD[0]: return 18 * seg(t, SWITCH, LEAD[0])
    if t < JAM[0]: return 18
    if t < SMACK: return 0
    if t < END[0]: return 42
    return 42 * (1 - seg(t, END[0], END[1] - 2))
ANG = np.cumsum([0] + [speed(t) for t in range(N)])

# ---------------- room (art px) ----------------
SCR = (58, 88, 198, 162); IN = (62, 94, 194, 158)          # screen frame / picture area
IW, IH = IN[2] - IN[0], IN[3] - IN[1]
STAND = (104, 196, 152, 206); BODY = (106, 181, 150, 196)
REELS = [(116, 172, 9), (140, 172, 9)]
LENS = (128 * U, 182 * U)
def room():
    im = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(im)
    for y in range(0, 206, 10):
        off = 0 if (y // 10) % 2 == 0 else 10
        for x in range(-20, S, 20): d.rectangle((x + off, y, x + off + 18, y + 8), fill=(19, 22, 30))
    d.rectangle((0, 206, S, S), fill=FLOOR)
    for y in (214, 226, 242): d.line((0, y, S, y), fill=FLOOR2)
    d.rectangle((0, 204, S, 206), fill=NAVY2)
    # screen: roller bar, hanging frame, pull tab
    d.rectangle((SCR[0] + 4, SCR[1] + 4, SCR[2] + 4, SCR[3] + 4), fill=(8, 9, 12))
    d.rectangle((SCR[0] - 6, SCR[1] - 6, SCR[2] + 6, SCR[1]), fill=(70, 76, 92)); d.rectangle((SCR[0] - 6, SCR[1] - 6, SCR[2] + 6, SCR[1] - 5), fill=(130, 136, 152))
    d.rectangle((SCR[0] - 8, SCR[1] - 7, SCR[0] - 5, SCR[1] + 1), fill=(40, 44, 56)); d.rectangle((SCR[2] + 5, SCR[1] - 7, SCR[2] + 8, SCR[1] + 1), fill=(40, 44, 56))
    d.rectangle(SCR, fill=(10, 11, 14))
    d.rectangle((SCR[0], SCR[3] - 2, SCR[2], SCR[3] + 1), fill=(70, 76, 92))
    d.line((128, SCR[3] + 1, 128, SCR[3] + 3), fill=(110, 116, 132))
    # stand (little wooden table)
    W1, W2, W3 = (84, 58, 40), (62, 42, 30), (104, 74, 50)
    d.rectangle((STAND[0] + 3, STAND[1] + 2, STAND[2] + 3, 207), fill=(8, 9, 12))
    d.rectangle((STAND[0], STAND[1], STAND[2], STAND[1] + 4), fill=W1); d.rectangle((STAND[0], STAND[1], STAND[2], STAND[1]), fill=W3)
    for x in (STAND[0] + 3, STAND[2] - 6): d.rectangle((x, STAND[1] + 5, x + 3, STAND[3]), fill=W2)
    # projector body
    x0, y0, x1, y1 = BODY
    d.rectangle((x0, y0, x1, y1), fill=(56, 62, 80)); d.rectangle((x0, y0, x1, y0 + 1), fill=(96, 104, 126))
    d.rectangle((x0, y1 - 1, x1, y1), fill=(34, 38, 52))
    for x in range(x0 + 4, x0 + 16, 3): d.line((x, y0 + 5, x, y1 - 4), fill=(36, 40, 54))      # vent
    d.rectangle((123, y0 - 2, 133, y0 + 3), fill=(30, 33, 44)); d.rectangle((125, y0 - 3, 131, y0 - 1), fill=(150, 156, 170))  # lens
    for (cx, cy, r) in REELS: d.line((cx, cy, cx, y0), fill=(30, 33, 44), width=2)             # reel arms
    return im.resize((W, W), Image.NEAREST).convert('RGBA')
ROOM = room()

def reels_layer(t):
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L); a = math.radians(ANG[t])
    on = SWITCH <= t < END[1]
    # film path between the reels and the body
    d.line((REELS[0][0] - 9, REELS[0][1] + 3, 120, BODY[1] + 2), fill=(26, 20, 14, 255))
    d.line((REELS[1][0] + 9, REELS[1][1] + 3, 136, BODY[1] + 2), fill=(26, 20, 14, 255))
    for i, (cx, cy, r) in enumerate(REELS):
        d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=(8, 8, 12, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(150, 156, 170, 255))
        d.ellipse((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), fill=(40, 34, 28, 255))    # film wound
        for k in range(3):
            b = a * (1 if i else 1.25) + k * 2 * math.pi / 3
            hx, hy = cx + math.cos(b) * 5, cy + math.sin(b) * 5
            d.ellipse((hx - 2, hy - 2, hx + 2, hy + 2), fill=(16, 16, 20, 255))
        d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=(200, 206, 220, 255))
    led = (LIME if on else (70, 30, 30)) if not (JAM[0] <= t < SMACK) else (RED if (t // 2) % 2 else (90, 20, 20))
    d.rectangle((BODY[2] - 6, BODY[1] + 5, BODY[2] - 4, BODY[1] + 7), fill=led + (255,))
    sw = BODY[1] + (8 if on else 11); d.rectangle((BODY[0] + 1, BODY[1] + 7, BODY[0] + 3, BODY[1] + 13), fill=(20, 22, 30, 255))
    d.rectangle((BODY[0] - 1, sw, BODY[0] + 3, sw + 2), fill=(RED if on else (150, 156, 170)) + (255,))
    big = L.resize((W, W), Image.NEAREST)
    if JAM[0] <= t < SMACK and t % 2:  # rattle
        big = Image.fromarray(np.roll(np.asarray(big), (2 if (t // 2) % 2 else -2), 1))
    return big

# ---------------- screen content (art px, IW x IH) ----------------
CREAM = (228, 222, 202); CREAM2 = (196, 188, 164); INK = (34, 32, 36)
NUMS = {n: glyphs(n, 5, INK) for n in '321'}
def grain(im, t, n=26, scratch=True, cols=((250, 248, 236), (60, 56, 50))):
    d = ImageDraw.Draw(im); r = random.Random(t * 7 + 1)
    for _ in range(n):
        x, y = r.randrange(IW), r.randrange(IH); d.point((x, y), fill=r.choice(cols))
    if scratch and r.random() < .6:
        x = r.randrange(6, IW - 6); d.line((x, 0, x + r.choice((-1, 0, 1)), IH), fill=cols[r.random() < .5])
def leader(t, k, num, burn=0):
    im = Image.new('RGB', (IW, IH), CREAM); d = ImageDraw.Draw(im); cx, cy = IW // 2, IH // 2
    d.pieslice((cx - 60, cy - 60, cx + 60, cy + 60), -90, -90 + 360 * k, fill=CREAM2)
    d.line((0, cy, IW, cy), fill=INK); d.line((cx, 0, cx, IH), fill=INK)
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=INK, width=2); d.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), outline=INK)
    d.ellipse((cx - 19, cy - 21, cx + 19, cy + 21), fill=CREAM)
    g = NUMS[num]; im.paste(g.convert('RGB'), (cx - g.width // 2, cy - g.height // 2), g)
    for x0 in (0, IW - 4):                                 # vignette edges
        d.rectangle((x0, 0, x0 + 3, IH), fill=CREAM2)
    grain(im, t)
    if burn > 0:                                           # melting burn hole, wobbly edge
        a = np.asarray(im).copy(); yy, xx = np.mgrid[0:IH, 0:IW]; bx, by = cx + 9, cy - 5
        ang = np.arctan2(yy - by, xx - bx); rr = np.hypot(xx - bx, (yy - by) * 1.15)
        edge = burn * (1 + .22 * np.sin(ang * 5 + t * .9) + .12 * np.sin(ang * 9 - t * 1.3))
        a[rr < edge + 5] = (255, 159, 10); a[rr < edge + 2.5] = (255, 240, 150); a[rr < edge] = (14, 10, 8)
        a[(rr < edge + 8) & (rr >= edge + 5)] = (150, 96, 50)
        im = Image.fromarray(a)
    return im
G35 = glyphs('35M+', 3, GOLD); GGI = glyphs('GIPHY', 2, WHT)
def gold_frame(t):
    im = Image.new('RGB', (IW, IH), NAVY); d = ImageDraw.Draw(im)
    for y in range(0, IH, 4): d.line((0, y, IW, y), fill=(18, 25, 44))
    # light sweep
    sx = ((t - REVEAL) * 7) % (IW + 60) - 30
    d.polygon([(sx, 0), (sx + 14, 0), (sx - 6, IH), (sx - 20, IH)], fill=(30, 42, 72))
    for y0 in (0, IH - 9):                                 # 35mm strip edges with sprocket holes
        d.rectangle((0, y0, IW, y0 + 8), fill=(10, 10, 12))
        off = ((t - REVEAL) * 3) % 12
        for x in range(-12 + off, IW, 12): d.rectangle((x, y0 + 2, x + 5, y0 + 6), fill=(236, 232, 214))
    def put(g, cx, cy, out=(40, 22, 6)):
        al = g.getchannel('A'); sh = Image.new('RGB', g.size, out)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)): im.paste(sh, (cx - g.width // 2 + dx, cy - g.height // 2 + dy), al)
        im.paste(g.convert('RGB'), (cx - g.width // 2, cy - g.height // 2), al)
    put(G35, IW // 2, IH // 2 - 7); put(GGI, IW // 2, IH // 2 + 14, (6, 6, 10))
    grain(im, t, 14, False, ((255, 233, 0), (60, 140, 255)))
    return im
def screen(t):
    """returns (RGB art image or None, brightness for beam)"""
    if t < SWITCH or t >= END[1]: return None, 0
    if t < LEAD[0]:
        v = (.4, .9, .2, 1, .6, 1, .8)[min(6, t - SWITCH)]
        c = tuple(int(30 + (x - 30) * v) for x in (240, 236, 220)); im = Image.new('RGB', (IW, IH), c); grain(im, t); return im, v
    if t < JAM[0]:
        i = (t - LEAD[0]) // 12; k = ((t - LEAD[0]) % 12) / 12
        return leader(t, k, '321'[i]), .9 + .1 * (t % 2)
    if t < SMACK:
        b = 0 if t < JAM[0] + 2 else (t - JAM[0] - 2) * 2.3
        return leader(t, .62, '1', b), .85
    if t < REVEAL:
        v = (1, .7, 1, .9)[t - SMACK]; return Image.new('RGB', (IW, IH), tuple(int(255 * v) for _ in range(3))), 1
    if t < END[0]: return gold_frame(t), 1
    v = (1, .5, .9, .2, .7, .1, .4, 0, .15, 0, 0, 0, 0, 0)[t - END[0]]
    c = tuple(int(30 + (x - 30) * v) for x in (240, 236, 220)); im = Image.new('RGB', (IW, IH), c); grain(im, t, 10); return im, v * .8
def jitter(t):
    if JAM[0] + 1 <= t < SMACK: return (0, (2, -3, 1, -2, 3, -1)[t % 6])
    return (0, 0)

def beam(fr, t, v):
    if v <= 0: return
    L = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = [q * U for q in IN]
    d.polygon([LENS, (x0, y0), (x1, y0)], fill=(255, 246, 210, int(34 * v)))
    d.polygon([LENS, (x0 + 70, y0), (x1 - 70, y0)], fill=(255, 246, 210, int(26 * v)))
    r = random.Random(t // 2)
    for j in range(22):                                     # dust in the light
        q = r.random(); y = LENS[1] - (LENS[1] - y0) * q; hw = (x1 - x0) / 2 * q
        x = LENS[0] + r.uniform(-hw, hw); s = 4
        d.rectangle((x, y, x + s - 1, y + s - 1), fill=(255, 250, 230, int(120 * v)))
    fr.alpha_composite(L)

def glow(a):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = [q * U for q in SCR]
    for k in range(8, 0, -1):
        p = k * 14; d.rectangle((x0 - p, y0 - p, x1 + p, y1 + p), fill=GOLD + (int(a * (1 - k / 9) * 50),))
    return im.filter(ImageFilter.GaussianBlur(20))

# ---------------- cats ----------------
IDLE = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
WIN = [(8, c) for c in range(6)]
def hop(t, a, b, hgt): return math.sin((t - a) / (b - a) * math.pi) * hgt if a <= t < b else 0
def mood(t, ph):
    if t < SWITCH or t >= END[1]: return anim(IDLE, t, 3), 3 * (1 + math.sin((t + ph) / 4)), 0, 0
    if t < JAM[0]:                                       # watching the countdown: nod on every count
        q = ((t - LEAD[0] + ph) % 6) / 6
        return anim([(6, c) for c in range(6)], t, 3), 10 * math.sin(q * math.pi), 6 * math.sin((t + ph) / 6), (.06 if q < .2 else 0)
    if t < SMACK:                                        # jam: shocked, trembling
        return anim([(5, c) for c in range(8)], t, 2), 6 + 4 * abs(math.sin(t * 1.9)), 4 * math.sin(t * 2.7), -.05
    if t < REVEAL: return anim([(5, c) for c in range(8)], t, 2), 12, 0, -.06
    if t < END[0] + 2:                                   # party
        q = ((t - REVEAL + ph) % 8) / 8
        return anim(WIN, t, 2), 64 * math.sin(q * math.pi), 22 * math.sin((t + ph) / 16 * 2 * math.pi), (.12 if q < .14 else (-.08 if q < .5 else 0))
    q = ((t + ph) % 6) / 6; return anim(IDLE, t, 3), 12 * math.sin(q * math.pi) * (1 - seg(t, END[0], END[1])), 0, 0
def cat06(t):                                            # left: switches the projector on
    rc, up, sx, sq = mood(t, 0)
    if HOP_A[0] <= t < HOP_A[1]:
        k = (t - HOP_A[0]) / (HOP_A[1] - HOP_A[0]); up, sx = hop(t, *HOP_A, 130), 90 * math.sin(k * math.pi)
        sq = -.12 if t - HOP_A[0] < 4 else (.12 if HOP_A[1] - t < 2 else 0); rc = anim([(4, c) for c in range(5)], t, 2)
    return squash(cell('06', *rc), sq), 166 + sx, 1000 - up
def cat23(t):                                            # right: smacks it
    rc, up, sx, sq = mood(t, 3)
    if HOP_B[0] <= t < HOP_B[1]:
        k = (t - HOP_B[0]) / (HOP_B[1] - HOP_B[0]); up, sx = hop(t, *HOP_B, 150), -110 * math.sin(k * math.pi)
        sq = -.12 if t - HOP_B[0] < 4 else (.14 if abs(t - SMACK) < 2 else 0); rc = anim([(4, c) for c in range(5)], t, 2)
    return squash(cell('23', *rc), sq), 860 + sx, 1000 - up

def bang(fr, x, y):
    d = ImageDraw.Draw(fr)
    d.rectangle((x - 6, y - 6, x + 18, y + 62), fill=(8, 8, 12)); d.rectangle((x, y, x + 12, y + 36), fill=YEL); d.rectangle((x, y + 44, x + 12, y + 56), fill=YEL)
def burst(fr, c, r0, r1, col=WHT, n=8, ph=0):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i * 2 * math.pi / n + ph; d.line((c[0] + math.cos(a) * r0, c[1] + math.sin(a) * r0, c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1), fill=col, width=6)

# ---------------- render ----------------
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=p['x'], y=p['y']) for j, p in enumerate(c3.SPK_T)]
def render(t):
    fr = ROOM.copy()
    if REVEAL - 2 <= t < END[0] + 4:
        k = min(1, (t - REVEAL + 2) / 4) * (1 if t < END[0] else max(0, 1 - (t - END[0]) / 4))
        fr.alpha_composite(glow(k * (0.85 + .15 * math.sin(t / 2))))
    im, v = screen(t)
    x0, y0 = IN[0] * U, IN[1] * U
    if im is None:
        ImageDraw.Draw(fr).rectangle((x0, y0, IN[2] * U - 1, IN[3] * U - 1), fill=(34, 36, 44))
    else:
        big = im.resize((IW * U, IH * U), Image.NEAREST); jx, jy = jitter(t)
        if jy: big = Image.fromarray(np.roll(np.asarray(big), jy * U, 0))
        fr.paste(big, (x0, y0))
    beam(fr, t, v)
    fr.alpha_composite(reels_layer(t))
    if 0 <= t - SWITCH < 4: burst(fr, (BODY[0] * U, (BODY[1] + 10) * U), 26, 46, YEL, 6, t)
    if 0 <= t - SMACK < 4: burst(fr, (512, BODY[1] * U - 10), 50, 90, WHT, 10, t * .3)
    if REVEAL <= t < END[0]:
        for i in range(8):
            ph = (t - REVEAL + i * 3) % 10
            sx = [SCR[0] * U - 20, SCR[2] * U + 20][i % 2]; sy = SCR[1] * U + 30 + (i // 2) * 80
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
    for f in (cat06, cat23):
        sp, x, feet = f(t); put_pet(fr, sp, x, feet)
    if JAM[0] + 2 <= t < SMACK + 2 and (t // 2) % 2 == 0: bang(fr, 166 - 6, 520); bang(fr, 860 - 6, 520)
    if REVEAL <= t < END[0] + 6: confetti(fr, t - REVEAL)
    if TITLE0 <= t < TITLE_OUT: c3.title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: c3.title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - SWITCH < 3: sh = ((0, 5), (2, -2), (0, 1))[t - SWITCH]
    if 0 <= t - JAM[0] < 4: sh = ((0, 8), (5, -4), (-3, 2), (1, 0))[t - JAM[0]]
    if 0 <= t - SMACK < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - SMACK]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {SMACK: .3, SMACK + 1: .12, REVEAL: .55, REVEAL + 1: .25, REVEAL + 2: .08, TITLE_DONE: .4, TITLE_DONE + 1: .18, TITLE_DONE + 2: .06}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

if __name__ == '__main__':
    os.makedirs(HERE + '/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact([int(x) for x in sys.argv[2].split(',')], HERE + '/out/contact.png', render); sys.exit()
    out = HERE + '/frames'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, HERE + '/out/weirdcats-35m-film-1024.gif', 1024, 128)
    encode(out, HERE + '/out/weirdcats-35m-film-x.gif', 720, 96)
    contact([0, 8, 12, 20, 32, 44, 56, 62, 66, 72, 80, 92, 104, 120, 130, 138], HERE + '/out/weirdcats-35m-film-contact.png', lambda f: Image.open(f'{out}/{f:03d}.png'))
    for f in sorted(os.listdir(HERE + '/out')):
        if f.endswith('.gif'): print(f, round(os.path.getsize(HERE + '/out/' + f) / 1e6, 2), 'MB')
