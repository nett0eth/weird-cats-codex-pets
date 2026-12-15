# 36M+ GIPHY views GIF "ALL ON 36" (roulette) - GPT version.
# Same story, timeline and code parts as ../giphy-36m/compose36.py (cats 10 + 13 from the site atlas at 2x, ball path
# 0 -> pop -> 36, board numbers, smack shake, milestone title 36M+ + VIEWS ON GIPHY caption, confetti, sparks, logo
# watermark, depurple). The art layers are GPT-6.3 Astra (Codex CLI, prompts/): gpt/bg.png casino corner,
# gpt/wheel.png top-down wheel (rotated every frame, squashed to an ellipse), gpt/chip.png gold chip + ball.
# Code only crops / scales / rotates / pastes / times; pocket angles are measured on the GPT wheel, so the ball lands
# in the real pocket 36 (European order, 13 pockets clockwise from the green 0).
import math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); GP = HERE + '/gpt/'
sys.path.insert(0, HERE + '/../giphy-36m')
import compose36 as c6
from compose36 import (W, U, N, FLICK, DROP, SMACK, POP, REVEAL, SINK, TITLE0, TITLE_DONE, TITLE_OUT, ORDER, NP, I36,
                       WANG, GOLD, YEL, WHT, glyphs, put_pet, confetti, spark, depurple, encode, contact, MARK, CAPI,
                       CAP_Y, SPK_T, burst, bang, chip_state, glow)
c3 = c6.c3

def tight(im): return im.crop(im.getchannel('A').getbbox())
def hard(im, th=128):
    a = np.asarray(im.convert('RGBA')).copy(); a[..., 3] = np.where(a[..., 3] > th, 255, 0); return Image.fromarray(a)
def q(im, k):                                        # flatten GPT noise to k flat colours (smaller GIF, same art)
    a = im.getchannel('A'); o = im.convert('RGB').quantize(k, method=Image.MAXCOVERAGE, kmeans=4, dither=Image.NONE).convert('RGBA'); o.putalpha(a); return o
def biggest(im):
    a = np.asarray(im).copy(); lab, n = ndi.label(a[..., 3] > 0)
    if n > 1:
        k = 1 + int(np.argmax(ndi.sum(np.ones_like(lab), lab, range(1, n + 1)))); a[..., 3] = np.where(lab == k, 255, 0)
    return tight(Image.fromarray(a))

# ---------------- GPT background ----------------
ROOM = q(Image.open(GP + 'bg.png').convert('RGBA'), 24).resize((W, W), Image.NEAREST)
SCREEN_C = (514, 420)                                # LED board screen centre (measured on the GPT art)
_b = np.asarray(ROOM).astype(int); _bul = (_b[..., 0] > 200) & (_b[..., 1] > 170) & (_b[..., 2] < 120)
_bul[:320] = False; _bul[520:] = False; _bul[:, :350] = False; _bul[:, 680:] = False
_lab, _n = ndi.label(_bul)
BULBS = sorted([(round(x), round(y)) for y, x in ndi.center_of_mass(_bul, _lab, range(1, _n + 1))], key=lambda p: (p[1], p[0]))

# ---------------- GPT wheel: measure pockets ----------------
_w = hard(Image.open(GP + 'wheel.png'))
WRAW = _w.crop(_w.getchannel('A').getbbox()); WS = max(WRAW.size)
_sq = Image.new('RGBA', (WS, WS), (0, 0, 0, 0)); _sq.alpha_composite(WRAW, ((WS - WRAW.width) // 2, (WS - WRAW.height) // 2)); WRAW = _sq
_wa = np.asarray(WRAW).astype(int); _c = WS / 2
def _cls(p):
    r, g, b = p[:3]
    if g > r + 40 and g > b: return 'G'
    if r > 180 and g < 80: return 'R'
    if r + g + b < 120: return 'K'
    return None
def _measure(rad):
    angs = np.arange(-90, 270, .2); lab = [_cls(_wa[int(_c + math.sin(math.radians(a)) * rad), int(_c + math.cos(math.radians(a)) * rad)]) for a in angs]
    runs = []; cur = None
    for a, l in zip(angs, lab):
        if l is None: cur = None; continue
        if cur and cur[0] == l and a - cur[2] < .5: cur[2] = a
        else: cur = [l, a, a]; runs.append(cur)
    if len(runs) > 1 and runs[0][0] == runs[-1][0] == 'G':                   # green wraps around -90
        runs[0][1] = runs[-1][1] - 360; runs.pop()
    runs = [r for r in runs if r[2] - r[1] > 3]
    return [(l, (a0 + a1) / 2) for l, a0, a1 in runs]
PK = _measure(WS * .335)
# GPT drew 35 pockets (green + 34 red/black) instead of 37: the ball still lands 13 pockets clockwise from the green 0,
# where 36 sits in the European order (ORDER.index(36) == 13), and that pocket is red like the real 36.
assert len(PK) > I36 and PK[0][0] == 'G' and PK[I36][0] == 'R', (len(PK), PK[:3])
PANG = [a for _, a in PK]                            # circle angle (deg, y down = clockwise) of pocket i clockwise from 0
PSPAN = 360 / len(PK)
R_IN, R_OUT, R_MID = WS * .255, WS * .395, WS * .335  # pocket ring radii in GPT px

# display size: outer x-radius 214 px, squashed to an ellipse
WC_PX = (511, 667); ROUT = 214; SQ = .29
SC = ROUT / (WS / 2)
RXPX = R_MID * SC / .81                              # compose36 keeps the ball at .81 * RX (pocket) and 1.12 * RX (track)
c6.WC = (WC_PX[0] / U, WC_PX[1] / U); c6.RX = RXPX / U; c6.RY = RXPX * SQ / U
c6.pocket_ang = lambda i, t: WANG[t] + PANG[i]

GRID = 168                                           # rotate on a pixel grid close to the art's own pixel size
WSMALL = np.asarray(q(hard(WRAW.resize((GRID, GRID), Image.BOX), 140), 20)).copy()
_yy, _xx = np.mgrid[0:GRID, 0:GRID]; _dx, _dy = _xx + .5 - GRID / 2, _yy + .5 - GRID / 2
_rr = np.hypot(_dx, _dy) * WS / GRID; _aa = np.degrees(np.arctan2(_dy, _dx))
_da = (_aa - PANG[I36] + 180) % 360 - 180
M36 = (np.abs(_da) < PSPAN * .42) & (_rr > R_IN) & (_rr < R_OUT) & (WSMALL[..., 0] > 150) & (WSMALL[..., 1] < 110)
DW, DH = 2 * ROUT, round(2 * ROUT * SQ)
SHADOW = Image.new('RGBA', (W, W), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).ellipse((WC_PX[0] - ROUT - 6, WC_PX[1] - DH // 2 + 4, WC_PX[0] + ROUT + 6, WC_PX[1] + DH // 2 + 14), fill=(0, 0, 0, 130))
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(5))
def wheel_layer(t, hi=0):
    a = WSMALL
    if hi:
        a = a.copy(); a[M36, :3] = (a[M36, :3] * (1 - hi) + np.array(GOLD) * hi).astype(np.uint8)
    im = Image.fromarray(a).rotate(-WANG[t], resample=Image.NEAREST, center=(GRID / 2, GRID / 2)).resize((DW, DH), Image.NEAREST)
    L = Image.new('RGBA', (W, W), (0, 0, 0, 0)); L.alpha_composite(im, (WC_PX[0] - DW // 2, WC_PX[1] - DH // 2)); return L

# ---------------- GPT chip + ball ----------------
_cp = Image.open(GP + 'chip.png').convert('RGBA')
CHIP_RAW = biggest(hard(_cp.crop((0, 0, 1080, _cp.height)), 200))
BALL = biggest(hard(_cp.crop((1080, 0, _cp.width, _cp.height)), 200)); BALL = BALL.resize((26, 26), Image.LANCZOS); BALL = hard(BALL, 100)
CHIP_D = 348
G36 = glyphs('36M+', 7, (60, 34, 6)); GGI = glyphs('GIPHY', 4, (60, 34, 6))
CHIP_BASE = CHIP_RAW.resize((CHIP_D, CHIP_D), Image.NEAREST)
_cb = CHIP_BASE.copy(); _c2 = CHIP_D // 2
_cb.alpha_composite(G36, (_c2 - G36.width // 2, _c2 - G36.height // 2 - 26)); _cb.alpha_composite(GGI, (_c2 - GGI.width // 2, _c2 + 34))
CHIP_TXT = _cb
def chip(t):
    im = CHIP_TXT.copy(); R = CHIP_D / 2
    sx = ((t - REVEAL) * 14) % 360 - 60                # glint
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon([(sx, 0), (sx + 26, 0), (sx - 40, 2 * R), (sx - 66, 2 * R)], fill=(255, 255, 240, 80))
    al0 = im.getchannel('A'); im.alpha_composite(gl); im.putalpha(al0); return im

def draw_ball(fr, t):
    p = c6.ball_pos(t)
    if p is None: return
    x, y = p[0] * U, p[1] * U
    if POP[0] <= t < POP[1]:                       # shadow on the wheel while airborne
        d = ImageDraw.Draw(fr); sx, sy = x, WC_PX[1]
        d.ellipse((sx - 10, sy - 4, sx + 10, sy + 4), fill=(0, 0, 0, 120))
    fr.alpha_composite(BALL, (round(x - BALL.width / 2), round(y - BALL.height / 2)))

# ---------------- board (numbers on the GPT screen, chasing bulbs = light on the GPT bulbs) ----------------
_g = Image.new('RGBA', (40, 40), (0, 0, 0, 0)); ImageDraw.Draw(_g).ellipse((8, 8, 32, 32), fill=YEL + (150,))
HALO = _g.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(HALO).rectangle((16, 16, 23, 23), fill=(255, 255, 230, 255))
TOP_ROW = [b for b in BULBS if b[1] < SCREEN_C[1]]; BOT_ROW = [b for b in BULBS if b[1] >= SCREEN_C[1]]
def board(fr, t):
    if t < FLICK or t >= SINK[1]: txt, col = '--', (90, 60, 20)
    elif t < DROP[1]: txt, col = str(ORDER[(t * 7) % NP]), ((210, 34, 38) if (t // 2) % 2 else (230, 230, 230))
    elif t < POP[1]: txt, col = '0', ((40, 220, 100) if (t // 2) % 2 else (10, 120, 50))
    else: txt, col = '36', (GOLD if (t // 2) % 2 else (255, 80, 60))
    g = glyphs(txt, 6, col); fr.alpha_composite(g, (SCREEN_C[0] - g.width // 2, SCREEN_C[1] - g.height // 2))
    if POP[1] <= t < SINK[1]:
        for row in (TOP_ROW, BOT_ROW):
            for i, (x, y) in enumerate(sorted(row)):
                if (i + t) % 3 == 0: fr.alpha_composite(HALO, (x - 20, y - 20))

# ---------------- render (same order and timings as compose36.render) ----------------
def render(t):
    fr = ROOM.copy()
    board(fr, t)
    cs = chip_state(t)
    if cs: fr.alpha_composite(glow(min(1, cs[0]) * (.85 + .15 * math.sin(t / 2)), int(cs[2])))
    hi = 0 if t < POP[1] else (1 if t < SINK[1] else 0) * (.5 + .5 * ((t // 2) % 2))
    wl = wheel_layer(t, hi)
    if SMACK <= t < SMACK + 4:
        wl = Image.fromarray(np.roll(np.asarray(wl), (-14, -8, 4, 0)[t - SMACK], 0))
    fr.alpha_composite(SHADOW); fr.alpha_composite(wl)
    draw_ball(fr, t)
    bp = c6.ball_pos
    if 0 <= t - FLICK < 4: burst(fr, (WC_PX[0] - RXPX, WC_PX[1]), 20, 44, YEL, 6, t)
    if 0 <= t - DROP[1] < 4: burst(fr, (int(bp(t)[0] * U), int(bp(t)[1] * U)), 16, 40, (40, 220, 100), 8, t)
    if 0 <= t - SMACK < 4: burst(fr, (WC_PX[0] + RXPX + 40, WC_PX[1] - 32), 50, 90, WHT, 10, t * .3)
    if 0 <= t - POP[1] < 4: burst(fr, (int(bp(t)[0] * U), int(bp(t)[1] * U)), 18, 50, GOLD, 8, t)
    for f in (c6.cat10, c6.cat13):
        sp, x, feet = f(t); put_pet(fr, sp, x, feet)
    if cs:
        s, wob, y = cs
        ch = chip(t); w2 = max(2, round(ch.width * s * wob)); h2 = max(2, round(ch.height * s))
        ch = ch.resize((w2, h2), Image.NEAREST)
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

KEY = [0, 8, 12, 24, 40, 46, 52, 60, 64, 68, 74, 80, 92, 110, 128, 138]
if __name__ == '__main__':
    O = HERE + '/out'; os.makedirs(O, exist_ok=True); B = O + '/weirdcats-36m-roulette-gpt'
    print('pockets', len(PK), 'green', round(PANG[0], 1), '36 at', round(PANG[I36], 1), 'bulbs', len(BULBS), 'RXPX', round(RXPX, 1))
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact([int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else KEY, O + '/contact.png', render); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'frame':
        render(int(sys.argv[2])).save(O + '/frame.png'); sys.exit()
    fr_dir = HERE + '/frames'
    if not os.environ.get('ENC'):
        shutil.rmtree(fr_dir, ignore_errors=True); os.makedirs(fr_dir)
        for t in range(N): render(t).save(f'{fr_dir}/{t:03d}.png')
    encode(fr_dir, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    encode(fr_dir, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    encode(fr_dir, B + '-x640.gif', 640, int(os.environ.get('MC3', 80)))
    contact(KEY, B + '-contact.png', lambda f: Image.open(f'{fr_dir}/{f:03d}.png'))
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
