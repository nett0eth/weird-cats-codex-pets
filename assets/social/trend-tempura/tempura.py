"""Trend GIF 2026-12-14: 'about to lose my tempura' (viral cat GIF pun) x ETH dump x mint at 0.0015.
Same engine as batch 26/27 (original head-turn sheets, caption_v3, logo top-left)."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from engine import *
from pieces import ease, path, S, draw_chart, series, sprite, plain, HEART, base_frame

FPS = 15
T = 7.4
PID = sys.argv[1] if len(sys.argv) > 1 else 'c10'
PX, PAWY = 760, 905
ORANGE = (255, 140, 30); FIRE_R = (230, 50, 30); FIRE_Y = (255, 222, 70); SMOKE = (120, 126, 140)

SER = series(26, 14, 2.7, 3, 11)          # steady dump (y grows = price falls)
BTN = (36, 44, 176, 70)

# ---- tempura shrimp (pixel pattern, s=8) ----
TEMP = [
    "..................XXX.",
    "..........XX.....XRRX.",
    "......XXXXbbXX..XRRrX.",
    "...XXXbBbBBbBBXXRRrX..",
    "..XbBBBbBBBbBBBXrRRX..",
    ".XbBbBBBBbBBbBBBXRRRX.",
    "XbBBBbBBbBBBBbBBXRrRRX",
    "XBBbBBBBBbBBBBBX.XXXX.",
    ".XBBBbBBbBBbBBX.......",
    "..XXBBBBBBBBXX........",
    "....XXXXXXXX..........",
]
TCOL = {'X': (0, 0, 0), 'R': (242, 96, 56), 'r': (255, 160, 110), 'B': (226, 160, 56), 'b': (252, 216, 120)}


def tempura(fr, x, y, burn, s=10):
    d = ImageDraw.Draw(fr)
    for j, r in enumerate(TEMP):
        for i, ch in enumerate(r):
            if ch == '.': continue
            c = TCOL[ch]
            if ch != 'X':
                c = tuple(int(v * (1 - 0.72 * burn) + 20 * burn) for v in c)
            d.rectangle((x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1), fill=c)


def plate(fr, cx, y):
    d = ImageDraw.Draw(fr)
    d.rectangle((cx - 104, y - 8, cx + 104, y + 24), fill=BLACK)
    d.rectangle((cx - 96, y - 4, cx + 96, y + 16), fill=(226, 230, 238))
    d.rectangle((cx - 72, y - 4, cx + 72, y + 4), fill=(196, 202, 214))


# ---- fire aura (chunky 8 px grid) ----
_MASK = {}


def cat_mask(d):
    if d not in _MASK:
        a = np.array(cell(PID, d, 2))[..., 3] > 0          # 800x800
        small = a.reshape(100, 8, 100, 8).max(axis=(1, 3))  # 8 px blocks
        _MASK[d] = small
    return _MASK[d]


def fire(fr, d, cx, cy, f, t):
    if f <= 0: return
    m = cat_mask(d)
    ox, oy = int(round(cx - ANCH[0] * 2)), int(round(cy - ANCH[1] * 2))
    lay = np.zeros((100, 100, 4), np.uint8)
    r1 = max(1, int(round(5 * f))); r2 = max(1, int(round(2.5 * f)))
    outer = ndi.binary_dilation(m, iterations=r1)
    inner = ndi.binary_dilation(m, iterations=r2)
    # flicker: shift outer rows upward with per-column noise
    rng = np.random.default_rng(int(t * FPS))
    up_ = ndi.binary_dilation(outer, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 0, 0]], bool), iterations=int(2 + 4 * f))
    cols = rng.random(100) < 0.55
    flick = up_ & ~outer & cols[None, :]
    lay[flick] = FIRE_R + (230,)
    lay[outer] = ORANGE + (235,)
    lay[inner] = FIRE_Y + (245,)
    im = Image.fromarray(lay, 'RGBA').resize((800, 800), Image.NEAREST)
    fr.alpha_composite(im, (ox, oy))
    # rising embers
    rnd = random.Random(5)
    ys, xs = np.nonzero(outer)
    top = ys.min() if len(ys) else 50
    for i in range(70):
        b = rnd.uniform(-1.2, T); life = rnd.uniform(0.5, 1.0)
        age = (t - b) % life
        col = rnd.choice(list(range(36, 66)))
        x = ox + col * 8 + int(8 * math.sin(age * 9 + i))
        y = oy + top * 8 + rnd.randint(0, 120) - int(age / life * 200 * f)
        k = age / life
        c = FIRE_Y if k < 0.35 else (ORANGE if k < 0.7 else FIRE_R)
        s = 16 if k < 0.5 else 8
        if rnd.random() < f:
            ImageDraw.Draw(fr).rectangle((x // 8 * 8, y // 8 * 8, x // 8 * 8 + s - 1, y // 8 * 8 + s - 1), fill=c)


def smoke(fr, cx, cy, k):
    rnd = random.Random(9); d = ImageDraw.Draw(fr)
    for i in range(16):
        x = cx + rnd.randint(-220, 220); y = cy - rnd.randint(120, 420) - int(k * 260)
        s = 24 if k < 0.5 else 16
        a = int(255 * (1 - k))
        if a <= 20: continue
        col = tuple(int(v * (1 - k) + 16 * k) for v in SMOKE)
        d.rectangle((x // 8 * 8 - s // 2, y // 8 * 8 - s // 2, x // 8 * 8 + s // 2, y // 8 * 8 + s // 2), fill=col)


def tiny_flame(fr, x, y, f, t):
    if f <= 0: return
    d = ImageDraw.Draw(fr); n = int(6 * f) + 2
    for i in range(n):
        h = int((3 + 3 * math.sin(t * 13 + i * 1.7)) * f) + 1
        for j in range(h):
            c = FIRE_Y if j < h * 0.4 else (ORANGE if j < h * 0.75 else FIRE_R)
            d.rectangle((x + i * 16, y - j * 16, x + i * 16 + 15, y - j * 16 + 15), fill=c)


def frame(t):
    clicked = t >= 5.15
    # fire intensity
    if t < 1.7: f = 0
    elif t < 2.6: f = ease((t - 1.7) / 0.9)
    elif t < 5.15: f = 1.0
    else: f = 0
    burn = min(1, max(0, (t - 2.0) / 2.6)) * (1 if t < 5.15 else 1)

    price = int(1512 - 63 * min(1, t / 4.2))
    def scr(s):
        dd = ImageDraw.Draw(s)
        if t < 4.4:
            n = int(6 + 20 * min(1, t / 3.8))
            draw_chart(s, SER, step=8, n=n, title='ETH')
            p = f"${price // 1000},{price % 1000:03d}"
            draw_text(s, p, s.width - 4 - text_w(p), 4, RED)
            if f > 0.5 and int(t * 6) % 2:
                dd.rectangle((0, 0, s.width - 1, s.height - 1), outline=RED)
        else:
            chart_s = Image.new('RGB', s.size, CHAR); draw_chart(chart_s, SER, step=8, n=26, title='ETH')
            s.paste(Image.blend(chart_s, Image.new('RGB', s.size, (4, 4, 6)), 0.75))
            pop = ease((t - 4.4) / 0.3)
            lbl = 'PUBLIC MINT IS OPEN'
            draw_text(s, lbl, s.width // 2 - text_w(lbl) // 2, 22, WHITE)
            hov = (not clicked) and t > 4.95
            if pop > 0.3:
                button(dd, s, *BTN, 'MINT 0.0015 ETH', GREEN, GREEN_D, hover=hov, press=4.95 < t < 5.25)
            if clicked:
                m = 'MINTED. 1 CAT'
                draw_text(s, m, s.width // 2 - text_w(m) // 2, 78, GREEN)
    fr = base_frame(scr)

    # plate + tempura on the desk (left)
    plate(fr, 250, 850)
    tempura(fr, 140, 742, burn)
    tiny_flame(fr, 186, 730, f * 0.8 if t > 2.2 else 0, t)
    if clicked and t < 6.6:
        smoke(fr, 250, 1040, min(1, (t - 5.15) / 1.4))

    # cat
    jx = int(8 * math.sin(t * 47)) if f > 0.6 else 0
    jy = int(4 * math.cos(t * 39)) if f > 0.6 else 0
    cx, cy = PX + jx, PAWY + jy
    shadow(fr, PX, PAWY)
    hx, hy = cat_head(cx, cy)
    cur = None
    if t >= 4.55:
        cur = path(t, [(4.55, 80, 1060), (4.95, *S(106, 58))])
        if clicked: cur = path(t, [(5.15, *S(106, 58)), (5.6, *S(112, 60)), (T, *S(112, 60))])
    if t < 4.4:
        d = look(hx, hy, *S(120, 50))
        if 1.7 < t < 2.0 or f > 0.9 and int(t * 4) % 3 == 0: d = 4
    elif not clicked:
        d = look(hx, hy, cur[0] + 8, cur[1] + 8) if cur else look(hx, hy, *S(106, 58))
    else:
        d = 4 if t < 6.6 else look(hx, hy, *S(106, 58))
    fire(fr, d, cx, cy, f, t)
    if clicked and t < 6.0:
        smoke(fr, cx, cy, min(1, (t - 5.15) / 0.85))
    paste_cat(fr, PID, d, cx, cy)
    if 5.15 <= t <= 5.55:
        bx, by = S(106, 58); burst(fr, bx, by, 110 + 140 * (t - 5.15) / 0.4, YEL, n=10)
    if clicked and t > 5.6:
        bob = int(10 * math.sin((t - 5.6) * 6))
        sprite(fr, HEART, int(hx + 110) // 8 * 8, int(hy - 340 + bob) // 8 * 8, 10)

    if t < 1.7: cap = 'ME CHECKING ETH'
    elif t < 4.5: cap = 'ABOUT TO LOSE|MY TEMPURA'
    else: cap = 'MINTED ONE. ZEN NOW'
    if cur is not None:
        fr.alpha_composite(CUR_P if (4.95 < t < 5.25) else CUR, (int(cur[0]) // 2 * 2, int(cur[1]) // 2 * 2))
    shake = (int(6 * math.sin(t * 53)), int(6 * math.cos(t * 41))) if 2.3 < t < 4.4 else (0, 0)
    if shake != (0, 0):
        b = Image.new('RGBA', fr.size, (0, 0, 0, 255)); b.alpha_composite(fr, shake); fr = b
    if '|' in cap:
        fr = C.apply_lines(fr, cap.split('|'), 9, bottom=28)
    else:
        fr = caption(fr, cap)
    watermark(fr)
    return fr


if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True)
    n = int(T * FPS)
    frames = [frame(i / FPS) for i in range(n)]
    name = f'out/weirdcats_tempura_{PID}'
    save_gif(frames, name + '.gif', FPS)
    idx = [5, 22, 32, 45, 62, 72, 80, 100]
    sh = Image.new('RGB', (4 * 320, 2 * 320))
    for i, k in enumerate(idx):
        sh.paste(frames[k].convert('RGB').resize((320, 320), Image.LANCZOS), ((i % 4) * 320, (i // 4) * 320))
    sh.save(name + '_sheet.png')
    print(os.path.getsize(name + '.gif') / 1e6, 'MB')
