# 34M+ GIPHY views GIF "ONE MORE TRY" (claw machine).
# Charcoal room, a claw machine with a marquee. Cat 21 (right) hops and drops a coin in the slot: the machine wakes up.
# Cat 05 (left) works the joystick: the claw slides over the pile, aims at the one gold capsule, drops, grabs it,
# wobbles at the top (suspense), carries it to the chute and lets go. The capsule rolls out of the prize door, bounces
# toward the camera, grows, and its gold lid pops off: inside a gold coin 34M+ / GIPHY. Milestone-standard title 34M+
# + VIEWS ON GIPHY, confetti, cats celebrate. The lid falls back, the capsule shrinks and hops back into the pile: loop.
# Reuses the 33M pipeline (title, caption, atlas pets, watermark, confetti, depurple, encode).
import math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../giphy-33m')
import compose33 as c3
from compose33 import (W, FPS, U, S, BG, FLOOR, FLOOR2, NAVY2, YEL, GOLD, ORG, RED, WHT, LIME, TEAL, BLUE,
                       glyphs, cell, anim, put_pet, confetti, spark, glow, squash, depurple, encode, contact, MARK, CAPI)
N = 144
c3.F.update({
'4': ['...##.', '..###.', '.#.##.', '#..##.', '######', '...##.', '...##.'],
'C': ['.#####', '##....', '##....', '##....', '##....', '##....', '.#####'],
'L': ['##....', '##....', '##....', '##....', '##....', '##....', '######'],
'A': ['.####.', '##..##', '##..##', '######', '##..##', '##..##', '##..##'],
})
TITLE = c3.title('34M+', 25)
c3.TITLE = TITLE; c3.NSTRIP = math.ceil(TITLE.width / c3.STRIP)
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
NSTRIP = c3.NSTRIP

# ---------------- timeline ----------------
HOP_C = (4, 16); COIN = (9, 15); COIN_IN = 15            # cat 21 drops the coin
MOVE = (18, 38)                                          # claw slides to the gold capsule
DROP = (38, 47); GRAB = 49; RISE = (51, 60)              # down, close, up
WOB = (60, 70)                                           # suspense wobble
BACK = (70, 82); LET = 83; FALL = (83, 89)               # carry to the chute, let go
OUT = (89, 102); REVEAL = 102                            # rolls out, grows, lid pops
TITLE0 = 105; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = 128
LID_BACK = (127, 132); HOME = (132, 143)                 # lid back on, capsule hops into the pile
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))

# ---------------- machine geometry (art px) ----------------
MX0, MX1 = 76, 180
MARQ = (MX0, 70, MX1, 92); GL = (MX0 + 6, 94, MX1 - 6, 154); PANEL = (MX0 - 4, 154, MX1 + 4, 170); BASE = (MX0, 170, MX1, 206)
RAIL_Y = 98; HOMEX = 94; CHUTE = (GL[0] + 2, 134, GL[0] + 24, 154); GOLDP = (156, 141); TOPY = 104; LOWY = 134
DOOR = (MX0 + 10, 180, MX0 + 34, 198); SLOT = (MX1 - 16, 176)
CAPR = 6
rp = random.Random(34)
PILE = []
for row, y in enumerate((150, 145, 140, 136)):
    x = CHUTE[2] + 6 + (row % 2) * 4
    while x < GL[2] - 4:
        if not (abs(x - GOLDP[0]) < 10 and abs(y - GOLDP[1]) < 6) and rp.random() < (1 if row < 2 else .55):
            PILE.append((x + rp.uniform(-1, 1), y + rp.uniform(-1, 1), rp.choice([RED, TEAL, YEL, LIME, ORG, BLUE, WHT, (255, 120, 150)])))
        x += 11
def ball(d, x, y, r, col, gold=False):
    top = GOLD if gold else col; bot = (0, 180, 168) if gold else tuple(int(v * .62) for v in col)
    d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=(8, 8, 12))
    d.pieslice((x - r, y - r, x + r, y + r), 180, 360, fill=top); d.pieslice((x - r, y - r, x + r, y + r), 0, 180, fill=bot)
    d.line((x - r, y, x + r, y), fill=(8, 8, 12)); d.rectangle((x - r // 2, y - r + 1, x - r // 2 + 1, y - r + 2), fill=WHT)

def room():
    im = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(im)
    for y in range(0, 206, 10):
        off = 0 if (y // 10) % 2 == 0 else 10
        for x in range(-20, S, 20): d.rectangle((x + off, y, x + off + 18, y + 8), fill=(19, 22, 30))
    d.rectangle((0, 206, S, S), fill=FLOOR)
    for y in (214, 226, 242): d.line((0, y, S, y), fill=FLOOR2)
    d.rectangle((0, 204, S, 206), fill=NAVY2)
    d.rectangle((MX0 + 4, MARQ[1] + 4, MX1 + 6, 207), fill=(8, 9, 12))                                       # shadow
    body, body2, body3 = (34, 70, 150), (24, 50, 110), (56, 100, 190)
    d.rectangle((MARQ[0], MARQ[1], MARQ[2], MARQ[3]), fill=body2); d.rectangle((MARQ[0], MARQ[1], MARQ[2], MARQ[1] + 1), fill=body3)
    d.rectangle((MARQ[0] + 6, MARQ[1] + 5, MARQ[2] - 6, MARQ[3] - 5), fill=(10, 12, 18))
    d.rectangle((MX0, GL[1] - 2, MX1, GL[3]), fill=body); d.rectangle((GL[0], GL[1], GL[2], GL[3]), fill=(16, 20, 32))
    for x in range(GL[0], GL[2], 6): d.line((x, GL[1], x, GL[1] + 2), fill=(22, 26, 40))
    d.rectangle((GL[0], RAIL_Y - 2, GL[2], RAIL_Y), fill=(110, 116, 132))                                    # rail
    d.rectangle(CHUTE, fill=(28, 32, 46)); d.rectangle((CHUTE[0], CHUTE[1], CHUTE[2], CHUTE[1] + 1), fill=(150, 156, 170))
    d.rectangle((CHUTE[0] + 3, CHUTE[1] + 3, CHUTE[2] - 3, CHUTE[3]), fill=(6, 7, 10))
    x0, y0, x1, y1 = PANEL; d.polygon([(x0, y0 + 4), (x1, y0 + 4), (x1 - 2, y0), (x0 + 2, y0)], fill=body3)
    d.rectangle((x0, y0 + 4, x1, y1), fill=body); d.rectangle((x0, y1 - 1, x1, y1), fill=body2)
    d.ellipse((MX1 - 30, y0 + 6, MX1 - 22, y0 + 12), fill=(150, 20, 24)); d.ellipse((MX1 - 30, y0 + 5, MX1 - 22, y0 + 10), fill=RED)     # button
    d.rectangle((MX0 + 14, y0 + 8, MX0 + 24, y0 + 12), fill=(16, 18, 26))                                    # joystick base
    d.rectangle(BASE, fill=body2); d.rectangle((BASE[0], BASE[1], BASE[2], BASE[1] + 1), fill=body3)
    for x in range(BASE[0] + 4, BASE[2] - 3, 8): d.line((x, BASE[1] + 4, x, BASE[3] - 3), fill=(30, 60, 128))
    d.rectangle(DOOR, fill=(10, 12, 18)); d.rectangle((DOOR[0], DOOR[1], DOOR[2], DOOR[1] + 2), fill=(70, 76, 92))
    sx, sy = SLOT; d.rectangle((sx - 5, sy - 7, sx + 5, sy + 7), fill=(70, 76, 92)); d.rectangle((sx - 1, sy - 4, sx + 1, sy + 4), fill=(6, 7, 10))
    d.rectangle((sx - 6, sy + 10, sx + 6, sy + 18), fill=(6, 8, 10))                                         # credit lcd
    return im.resize((W, W), Image.NEAREST).convert('RGBA')
ROOM = room()
MARQ_TXT = glyphs('CLAW', 5, YEL)

# ---------------- claw ----------------
def claw_state(t):
    """carriage x, claw y, open 0..1, carrying"""
    x, y, op, carry = HOMEX, TOPY, 0, False
    if t < MOVE[0]: pass
    elif t < MOVE[1]:
        k = seg(t, *MOVE); x = HOMEX + (GOLDP[0] - HOMEX) * (ease_io(k) + .12 * math.sin(k * math.pi) * (k > .6))
    elif t < GRAB:
        x = GOLDP[0]; k = seg(t, *DROP); y = TOPY + (LOWY - TOPY) * ease_io(k); op = min(1, k * 2)
    elif t < RISE[0]: x, y, op = GOLDP[0], LOWY, 1 - seg(t, GRAB, RISE[0]); carry = True
    elif t < WOB[0]: x = GOLDP[0]; y = LOWY + (TOPY - LOWY) * ease_io(seg(t, *RISE)); carry = True
    elif t < WOB[1]: x = GOLDP[0] + 2.5 * math.sin((t - WOB[0]) * 1.6) * (1 - seg(t, *WOB) * .6); carry = True
    elif t < BACK[1]: x = GOLDP[0] + (HOMEX - GOLDP[0]) * ease_io(seg(t, *BACK)); carry = True
    elif t < LET: carry = True
    elif t < LET + 8: op = 1 - seg(t, LET + 4, LET + 8)
    return x, y, op, carry
def draw_claw(d, x, y, op, sway=0):
    x = x; d.rectangle((x - 5, RAIL_Y - 3, x + 5, RAIL_Y + 2), fill=(150, 156, 170)); d.rectangle((x - 5, RAIL_Y - 3, x + 5, RAIL_Y - 2), fill=(210, 214, 224))
    d.line((x, RAIL_Y + 2, x + sway, y - 4), fill=(180, 186, 200))
    cx = x + sway; d.rectangle((cx - 4, y - 5, cx + 4, y - 1), fill=(196, 202, 214)); d.rectangle((cx - 4, y - 5, cx + 4, y - 4), fill=WHT)
    spread = 2 + op * 4
    for s in (-1, 1):
        d.line((cx + s * 3, y - 1, cx + s * (3 + spread), y + 5), fill=(196, 202, 214), width=2)
        d.line((cx + s * (3 + spread), y + 5, cx + s * (1 + spread * .5), y + 9), fill=(196, 202, 214), width=2)

# ---------------- big capsule ----------------
def big_capsule(r, lid):
    """art-res capsule of radius r; lid 0 closed, 1 lid removed. returns (bottom+coin image, lid image) at full res"""
    n = int(2 * r + 6); c = n / 2
    a = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(a)
    d.ellipse((c - r - 1, c - r - 1, c + r + 1, c + r + 1), fill=(8, 8, 12, 255))
    d.pieslice((c - r, c - r, c + r, c + r), 0, 180, fill=(0, 170, 160, 255))
    for i in range(0, int(r), 3): d.arc((c - r + i, c - r + i, c + r - i, c + r - i), 20, 160, fill=(0, 140, 132, 255))
    d.line((c - r, c, c + r, c), fill=(8, 8, 12, 255), width=1)
    L = Image.new('RGBA', (n, n), (0, 0, 0, 0)); e = ImageDraw.Draw(L)
    e.pieslice((c - r - 1, c - r - 1, c + r + 1, c + r + 1), 180, 360, fill=(8, 8, 12, 255))
    e.pieslice((c - r, c - r, c + r, c + r), 180, 360, fill=GOLD + (255,))
    e.pieslice((c - r + 3, c - r + 3, c + r - 3, c + r - 3), 200, 250, fill=(255, 226, 120, 255))
    e.rectangle((c - r, c - 3, c + r, c), fill=(200, 140, 20, 255)); e.line((c - r, c, c + r, c), fill=(8, 8, 12, 255))
    return a.resize((n * U, n * U), Image.NEAREST), L.resize((n * U, n * U), Image.NEAREST)
LAB_TOP = glyphs('34M+', 5, (40, 22, 6)); LAB_BOT = glyphs('GIPHY', 3, (40, 22, 6))
BIG = (128, 140, 48)
def capsule_state(t):
    """None, or (cx, cy, r, lid_k, lid_dx, lid_dy, lid_rot) in art px"""
    if FALL[0] <= t < OUT[0]: return None
    if OUT[0] <= t < REVEAL:
        k = seg(t, *OUT); kk = ease_io(k)
        x = DOOR[0] + 12 + (BIG[0] - DOOR[0] - 12) * kk; y = 192 + (BIG[1] - 192) * kk - math.sin(k * math.pi) * 34
        return x, y, CAPR + (BIG[2] - CAPR) * kk ** 1.4, 0, 0, 0, 0
    if REVEAL <= t < LID_BACK[0]:
        a = t - REVEAL; return BIG[0], BIG[1] + 2 * math.sin(t / 3), BIG[2], min(1, (a + 1) / 4), a * 9, -a * 18 + a * a * .25, -a * 14
    if LID_BACK[0] <= t < LID_BACK[1]:
        k = seg(t, *LID_BACK); return BIG[0], BIG[1], BIG[2], 1 - k, 0, -(1 - ease(k)) * 160, 0
    if HOME[0] <= t < HOME[1]:
        k = ease_io(seg(t, *HOME)); x = BIG[0] + (GOLDP[0] - BIG[0]) * k; y = BIG[1] + (GOLDP[1] - BIG[1]) * k - math.sin(k * math.pi) * 40
        return x, y, BIG[2] + (CAPR - BIG[2]) * k ** .7, 0, 0, 0, 0
    return None
def draw_big(fr, st):
    cx, cy, r, lk, ldx, ldy, lrot = st
    if r < 9: return
    cup, lid = big_capsule(r, 1 if lk > 0 else 0); n = cup.width
    ox, oy = int(cx * U - n / 2), int(cy * U - n / 2)
    fr.alpha_composite(cup, (ox, oy))
    if lk > 0 and r > 40:
        rise = r * .42 * ease_io(lk); cr = r * .72; n2 = int(2 * cr + 6); c = n2 / 2
        co = Image.new('RGBA', (n2, n2), (0, 0, 0, 0)); e = ImageDraw.Draw(co)
        e.ellipse((c - cr - 1, c - cr - 1, c + cr + 1, c + cr + 1), fill=(8, 8, 12, 255)); e.ellipse((c - cr, c - cr, c + cr, c + cr), fill=GOLD + (255,))
        e.ellipse((c - cr + 3, c - cr + 3, c + cr - 3, c + cr - 3), outline=(200, 140, 20, 255), width=2)
        e.rectangle((c - cr * .55, c - cr * .72, c - cr * .55 + 4, c - cr * .72 + 2), fill=(255, 250, 220, 255))
        co = co.resize((n2 * U, n2 * U), Image.NEAREST)
        # cup front rim drawn over the coin's bottom so it sits inside
        fr.alpha_composite(co, (int(cx * U - co.width / 2), int((cy - rise) * U - co.height / 2)))
        front = cup.crop((0, int(cup.height * .62), cup.width, cup.height)); fr.alpha_composite(front, (ox, oy + int(cup.height * .62)))
        ct = (cx * U, (cy - rise) * U)
        fr.alpha_composite(LAB_TOP, (int(ct[0] - LAB_TOP.width / 2), int(ct[1] - r * U * .12 - LAB_TOP.height / 2)))
        fr.alpha_composite(LAB_BOT, (int(ct[0] - LAB_BOT.width / 2), int(ct[1] + r * U * .3 - LAB_BOT.height / 2)))
    if lk == 0 or ldy > -9000:
        L = lid.rotate(lrot, resample=Image.NEAREST, expand=True) if lrot else lid
        fr.alpha_composite(L, (int(cx * U - L.width / 2 + ldx * U), int(cy * U - L.height / 2 + ldy * U)))

# ---------------- cats ----------------
IDLE = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
WIN = [(8, c) for c in range(6)]
def hop(t, a, b, hgt): return math.sin((t - a) / (b - a) * math.pi) * hgt if a <= t < b else 0
def mood(t, ph):
    if t < COIN_IN or t >= HOME[1]: return anim(IDLE, t, 3), 3 * (1 + math.sin((t + ph) / 4)), 0, 0
    if t < RISE[0]:
        q = ((t + ph) % 6) / 6; return anim([(4, c) for c in range(5)], t, 2), 14 * math.sin(q * math.pi), 0, (.08 if q < .2 else 0)
    if t < OUT[0]:                                       # suspense: shake, lean in
        return anim([(5, c) for c in range(8)], t, 2), 4 + 3 * abs(math.sin(t * 1.7)), 3 * math.sin(t * 2.3), -.04
    if t < REVEAL: return anim([(5, c) for c in range(8)], t, 2), 10 + (t - OUT[0]) * 2, 0, -.06
    if t < LID_BACK[0] + 2:
        q = ((t - REVEAL + ph) % 8) / 8
        return anim(WIN, t, 2), 64 * math.sin(q * math.pi), 20 * math.sin((t + ph) / 16 * 2 * math.pi), (.12 if q < .14 else (-.08 if q < .5 else 0))
    q = ((t + ph) % 6) / 6; return anim(IDLE, t, 3), 12 * math.sin(q * math.pi), 0, 0
def cat21(t):                                            # right: coin
    rc, up, sx, sq = mood(t, 2)
    if HOP_C[0] <= t < HOP_C[1]:
        k = (t - HOP_C[0]) / (HOP_C[1] - HOP_C[0]); up, sx = hop(t, *HOP_C, 120), -70 * math.sin(k * math.pi)
        sq = -.12 if t - HOP_C[0] < 4 else (.12 if HOP_C[1] - t < 2 else 0); rc = anim([(4, c) for c in range(5)], t, 2)
    return squash(cell('21', *rc), sq), 862 + sx, 1000 - up
def cat05(t, jx):                                        # left: joystick
    rc, up, sx, sq = mood(t, 0)
    if MOVE[0] <= t < BACK[1] and not (WOB[0] <= t < WOB[1]): sx += jx * 10; up = 4
    return squash(cell('05', *rc), sq), 164 + sx, 1000 - up

# ---------------- render ----------------
def render(t):
    fr = ROOM.copy(); d = ImageDraw.Draw(fr)
    on = COIN_IN <= t < HOME[1]
    st = capsule_state(t)
    if st and REVEAL - 4 <= t < LID_BACK[1] + 4:
        k = min(1, (t - REVEAL + 4) / 4) * (1 if t < LID_BACK[1] else max(0, 1 - (t - LID_BACK[1]) / 4))
        fr.alpha_composite(glow(320 + 22 * math.sin(t / 3), k))
    # marquee bulbs + text
    x0, y0, x1, y1 = [v * U for v in MARQ]
    bulbs = [(x, y0 + 8) for x in range(x0 + 10, x1 - 4, 22)] + [(x, y1 - 8) for x in range(x0 + 10, x1 - 4, 22)]
    for i, (bx, by) in enumerate(bulbs):
        lit = ((i + t // (1 if on else 4)) % (3 if on else 6)) == 0
        d.rectangle((bx - 4, by - 4, bx + 4, by + 4), fill=(YEL if lit else (90, 80, 40)) if not (on and i % 2) else (TEAL if lit else (30, 70, 70)))
    txt = MARQ_TXT if (on and (t // 2) % 2 == 0) or not on else glyphs('CLAW', 5, WHT)
    fr.alpha_composite(txt, ((x0 + x1) // 2 - txt.width // 2, (y0 + y1) // 2 - txt.height // 2))
    # pile + claw at art res inside the glass
    gl = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    cx_, cy_, op, carry = claw_state(t)
    for (x, y, c) in PILE: ball(g, round(x), round(y), CAPR - 1, c)
    gold_in_pile = t < GRAB or t >= HOME[1]
    if gold_in_pile: ball(g, *GOLDP, CAPR, None, gold=True)
    if carry: ball(g, round(cx_), round(cy_ + 6), CAPR, None, gold=True)
    if FALL[0] <= t < FALL[1]:
        k = seg(t, *FALL); ball(g, HOMEX, round(TOPY + 6 + (CHUTE[1] + 10 - TOPY - 6) * k * k), CAPR, None, gold=True)
    draw_claw(g, round(cx_), round(cy_), op)
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).rectangle(GL, fill=255)
    gl.putalpha(Image.fromarray(np.minimum(np.asarray(gl.getchannel('A')), np.asarray(m))))
    fr.alpha_composite(gl.resize((W, W), Image.NEAREST))
    for i in range(3):                                   # glass shine
        sx = GL[0] * U + 40 + i * 18; d.line((sx, GL[1] * U + 12, sx - 30, GL[1] * U + 90), fill=(60, 70, 96), width=4 - i)
    # joystick
    jx = 0
    if MOVE[0] <= t < MOVE[1]: jx = 1 if seg(t, *MOVE) < .7 else -1
    elif BACK[0] <= t < BACK[1]: jx = -1
    elif DROP[0] <= t < DROP[0] + 3 or GRAB <= t < GRAB + 2: jx = 0
    bx, by = (MX0 + 19) * U, (PANEL[1] + 10) * U
    tx, ty = bx + jx * 18, by - 44
    d.line((bx, by, tx, ty), fill=(30, 32, 40), width=9); d.line((bx, by, tx, ty), fill=(150, 156, 170), width=5)
    d.ellipse((tx - 14, ty - 14, tx + 14, ty + 14), fill=(8, 8, 12)); d.ellipse((tx - 11, ty - 11, tx + 11, ty + 11), fill=RED); d.rectangle((tx - 6, ty - 7, tx - 2, ty - 4), fill=WHT)
    # credit lcd
    sx, sy = SLOT; cr = glyphs('1' if on else '0', 2, YEL if on else (70, 74, 86)); fr.alpha_composite(cr, (sx * U - cr.width // 2, (sy + 11) * U + 2))
    if COIN_IN <= t < COIN_IN + 5:
        for i in range(6):
            a = i * math.pi / 3 + t; d.line((sx * U + math.cos(a) * 30, sy * U + math.sin(a) * 30, sx * U + math.cos(a) * 46, sy * U + math.sin(a) * 46), fill=YEL, width=5)
    if FALL[1] <= t < FALL[1] + 4:                       # thunk at the prize door
        for i in range(6):
            a = i * math.pi / 3 + t; c = ((DOOR[0] + DOOR[2]) * U // 2, (DOOR[1] + DOOR[3]) * U // 2)
            d.line((c[0] + math.cos(a) * 50, c[1] + math.sin(a) * 40, c[0] + math.cos(a) * 70, c[1] + math.sin(a) * 56), fill=WHT, width=5)
    if WOB[0] <= t < WOB[1] and (t // 2) % 2 == 0:       # "!" over the claw
        e = glyphs('1', 6, WHT); ex = int(cx_ * U) - 6; ey = (RAIL_Y - 18) * U
        d.rectangle((ex - 4, ey - 4, ex + 16, ey + 58), fill=(8, 8, 12)); d.rectangle((ex, ey, ex + 12, ey + 34), fill=YEL); d.rectangle((ex, ey + 42, ex + 12, ey + 54), fill=YEL)
    # coin flying into the slot
    if COIN[0] <= t < COIN[1]:
        k = seg(t, *COIN); px = 820 + (SLOT[0] * U - 820) * k; py = 560 + (SLOT[1] * U - 560) * k - math.sin(k * math.pi) * 90
        w = int(14 * abs(math.cos(t * 1.3))) + 3; d.ellipse((px - w - 3, py - 17, px + w + 3, py + 17), fill=(8, 8, 12)); d.ellipse((px - w, py - 14, px + w, py + 14), fill=GOLD)
    for f in (lambda t: cat05(t, jx), cat21):
        sp, x, feet = f(t); put_pet(fr, sp, x, feet)
    if st: draw_big(fr, st)
    if REVEAL <= t < LID_BACK[0] + 6: confetti(fr, t - REVEAL)
    if REVEAL <= t < LID_BACK[0]:
        for i in range(6):
            ph = (t - REVEAL + i * 3) % 10; a = i * math.pi / 3 + .4
            if ph < 6: spark(fr, int(512 + math.cos(a) * 236), int(560 + math.sin(a) * 236), [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
    if TITLE0 <= t < TITLE_OUT: c3.title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: c3.title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in c3.SPK_T:
        q_ = t - (p['s'] - c3.TITLE_DONE + TITLE_DONE)
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - COIN_IN < 4: sh = ((0, 6), (3, -3), (-2, 1), (1, 0))[t - COIN_IN]
    if 0 <= t - FALL[1] < 4: sh = ((0, 9), (4, -4), (-2, 2), (1, 0))[t - FALL[1]]
    if 0 <= t - REVEAL < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - REVEAL]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if 0 <= t - LID_BACK[1] < 3: sh = ((0, 6), (2, -2), (0, 1))[t - LID_BACK[1]]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {REVEAL: .55, REVEAL + 1: .25, REVEAL + 2: .08, TITLE_DONE: .4, TITLE_DONE + 1: .18, TITLE_DONE + 2: .06, COIN_IN: .1}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

if __name__ == '__main__':
    os.makedirs(HERE + '/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact([int(x) for x in sys.argv[2].split(',')], HERE + '/out/contact.png', render); sys.exit()
    out = HERE + '/frames'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, HERE + '/out/weirdcats-34m-claw-1024.gif', 1024, 128)
    encode(out, HERE + '/out/weirdcats-34m-claw-x.gif', 720, 96)
    contact([0, 12, 16, 28, 42, 50, 58, 64, 76, 86, 94, 100, 104, 116, 130, 138], HERE + '/out/weirdcats-34m-claw-contact.png', lambda f: Image.open(f'{out}/{f:03d}.png'))
    for f in sorted(os.listdir(HERE + '/out')):
        if f.endswith('.gif'): print(f, round(os.path.getsize(HERE + '/out/' + f) / 1e6, 2), 'MB')
