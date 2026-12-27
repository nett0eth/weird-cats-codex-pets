# 41M+ GIPHY views GIF "RED DOT" (viral cat vs laser pointer), made in the cloud, no GPT run.
# Room = GPT-painted hallway plate of the 38M GIF, mirrored, counter removed, regraded to a night scene.
# Cats = original site atlas cells 03 / 05 / 25 (head turns = atlas look rows 9-10). Title block = milestone standard (compose33).
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/a/'
src = open(HERE + '/compose33.py', encoding='utf-8').read().split('# ---------------- pets ----------------')[0]
src = src.replace("TITLE = title('33M+', 25)", "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\nTITLE = title('41M+', 25)")
g = {'__file__': HERE + '/compose33.py'}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, TEAL, TITLE, CAPI, MARK, title_flip, NSTRIP, grid = [g[k] for k in 'W FPS YEL GOLD WHT TEAL TITLE CAPI MARK title_flip NSTRIP grid'.split()]
TITLE_Y = g['TITLE_Y']; CAP_Y = g['CAP_Y']; RED = (255, 40, 48); N = 150
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

# ---------------- room ----------------
def room():
    a = np.asarray(Image.open(A + 'hall.png').convert('RGB')).astype(np.float32)[:, ::-1].copy()
    src_x = slice(1024 - 412 , 1024 - 412 + 205)                    # plain wall beside the counter
    a[352:470, 410:615] = a[470:588 - 14, 410:615][:104].repeat(2, 0)[:118]
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    lamp = np.clip(1.15 - np.hypot(xx - 70, (yy - 520) * .8) / 620, 0, 1)
    lamp = np.round(lamp * 9) / 9
    lum = a.mean(2, keepdims=True)
    cold = (a * .45 + lum * .55) * np.array([.42, .60, 1.0]) * .86
    warm = a * np.array([1.0, .92, .85])
    k = (lamp ** 1.1)[..., None]; out = cold * (1 - k) + warm * k
    wall = (yy >= 343) & (yy < 576) & (lum[..., 0] < 40)
    out[wall] = out[wall] * .75 + np.array([10, 20, 48]) * .55
    base = np.median(out[350:372, 420:760].reshape(-1, 3), 0)          # the wall goes on up to the ceiling, darker in steps
    for y in range(343): out[y] = base * (1 - .52 * math.floor((343 - y) / 38) / 9)
    for y in range(343, 352):                                          # close the seam and the open end of the door frame
        m = (np.abs(out[352] - base).sum(1) < 40); out[y][m] = base
    # moonlight patches from the paper door across the floor
    im = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(im)
    for i in range(3):
        for j in range(2):
            x0 = 226 - i * 17 - j * 26; y0 = 158 + j * 19 + i * 2
            d.polygon([(x0, y0), (x0 + 13, y0), (x0 - 9, y0 + 16), (x0 - 22, y0 + 16)], fill=60)
    for i in range(4):                                                 # moonlit door grid thrown on the wall
        for j in range(3):
            x0 = 92 + i * 20; y0 = 20 + j * 24 + i * 3; d.polygon([(x0, y0), (x0 + 17, y0 + 2), (x0 + 17, y0 + 23), (x0, y0 + 21)], fill=20)
    m = np.asarray(im.resize((W, W), Image.NEAREST)).astype(np.float32)[..., None] / 255
    out = out + m * np.array([70, 120, 170])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
ROOM = room()

# ---------------- cats ----------------
S = 5 / 3; CW, CH = round(192 * S), round(208 * S); FOOT = round(198 * S)
_c = {}
def cell(pid, r, c):
    if (pid, r, c) not in _c:
        a = np.asarray(Image.open(A + f'sheet_{pid}.png').convert('RGBA').crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))).copy()
        a[..., 3] = np.where(a[..., 3] > 110, 255, 0); a[a[..., 3] == 0] = 0
        _c[pid, r, c] = Image.fromarray(a).resize((CW, CH), Image.NEAREST)
    return _c[pid, r, c]
HOME = {'03': (180, 872), '05': (512, 908), '25': (844, 872)}
def look(pid, x, feet, tx, ty):
    dx, dy = tx - x, ty - (feet - 190)
    k = round(((math.atan2(dx, -dy) + 2 * math.pi) % (2 * math.pi)) / (math.pi / 8)) % 16
    return (9 if k < 8 else 10, k % 8)
def lit(sp, x, dot, power, rim):
    """scene light on the cat: cool night shade, warm edge from the lamp (left), red spill from the laser"""
    a = np.asarray(sp).astype(np.float32); al = a[..., 3] > 0; xx = np.arange(sp.width)[None, :] / sp.width
    near = np.clip(1.15 - (x / W), .25, 1)
    warm = np.round(np.clip(1.0 - xx * 1.5, 0, 1) * 4) / 4 * near
    mul = np.stack([.86 + .24 * warm, .90 + .10 * warm, 1.02 - .14 * warm], 2)
    a[..., :3] = a[..., :3] * mul
    if power > 0:
        cx, cy = dot; yy = np.arange(sp.height)[:, None]; px = np.arange(sp.width)[None, :]
        r = np.round(np.clip(1 - np.hypot(px - cx, yy - cy) / rim, 0, 1) * 4) / 4 * power
        a[..., 0] += r * 95; a[..., 1] -= r * 14; a[..., 2] -= r * 10
    a[~al] = 0; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def put_cat(fr, pid, x, feet, rc, dot, power, z=0, sq=1.0, rot=0, rim=420, dark=1):
    base = cell(pid, *rc)
    # contact shadow (shrinks and fades as the cat leaves the floor)
    k = max(.35, 1 - z / 260); sh = Image.new('RGBA', (76, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(sh); w = 33 * k
    d.ellipse((38 - w, 8 - 6 * k, 38 + w, 8 + 6 * k), fill=(4, 5, 14, int(110 * k))); d.ellipse((38 - w * .78, 8 - 4 * k, 38 + w * .78, 8 + 4 * k), fill=(4, 5, 14, int(190 * k)))
    sh = sh.resize((76 * 5, 80), Image.NEAREST); fr.alpha_composite(sh, (round(x - 190 - 6 + 14), round(feet - 44)))
    if z == 0:                                                                          # soft reflection in the polished floor
        rf = base.crop((0, 0, CW, FOOT)).transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, CW, 70)); a = np.asarray(rf).copy()
        a[..., 3] = (a[..., 3] * np.linspace(.30, 0, 70)[:, None]).astype(np.uint8); fr.alpha_composite(Image.fromarray(a), (round(x - CW / 2), round(feet - 2)))
    ox, oy = x - CW / 2, feet - z - FOOT
    sp = lit(base, x, (dot[0] - ox, dot[1] - oy), power, rim)
    if sq != 1.0:
        h = round(FOOT * sq); wd = round(CW * (2 - sq) ** .6); sp = sp.crop((0, 0, CW, FOOT)).resize((wd, h), Image.NEAREST); ox, oy = x - wd / 2, feet - z - h
    if rot:
        s2 = sp.rotate(rot, Image.NEAREST, expand=True); ox -= (s2.width - sp.width) / 2; oy -= (s2.height - sp.height) / 2; sp = s2
    ox, oy = round(ox), round(oy)
    fr.alpha_composite(sp, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))

# ---------------- timeline ----------------
POUNCE, LAND = 30, 38            # middle cat jumps on the dot ... and the dot ends up on its forehead
NOTICE, LEAP, HIT = 46, 57, 64   # side cats notice, wiggle, leap
FLY, TR0, TR1 = 74, 80, 104      # dot escapes up the wall, writes 41M+
POOF = 90                        # brawl cloud is gone
FLASH = 107; TDONE = FLASH; TOUT = 138
HEAD = (505, 700)                # forehead of the middle cat
START = (150, 936)
G = grid('41M+'); U = 25; X0 = W // 2 - G.shape[1] * U // 2; Y0 = TITLE_Y - 7 * U // 2
def stroke():
    """walk the pixels of 41M+ glyph by glyph like a pen"""
    todo = {(x, y) for y, x in zip(*np.nonzero(G))}; out = []; gx = [0, 7, 14, 22, 99]
    for i in range(4):
        cells = {c for c in todo if gx[i] <= c[0] < gx[i + 1]}; cur = min(cells, key=lambda c: (c[0] + c[1] * .5))
        if i == 0: cur = min(cells, key=lambda c: (c[1], c[0]))
        while cells:
            out.append(cur); cells.discard(cur)
            if cells: cur = min(cells, key=lambda c: (max(abs(c[0] - cur[0]), abs(c[1] - cur[1])), c[0] + .1 * c[1]))
    return out
ST = stroke()
def cellpos(c): return (X0 + c[0] * U + U / 2, Y0 + c[1] * U + U / 2)
KEYS = [(0, START), (5, (340, 760)), (9, (690, 958)), (14, (690, 958)), (19, (330, 962)), (22, (330, 962)), (27, (640, 952)), (LAND - 2, (640, 952)), (LAND, HEAD)]
def dotpos(t):
    if t <= LAND:
        for (a, p), (b, q) in zip(KEYS, KEYS[1:]):
            if a <= t <= b:
                k = ease((t - a) / (b - a)); x, y = lerp(p[0], q[0], k), lerp(p[1], q[1], k)
                if p == q: x += (0, 7, 0, -7)[t % 4]; y += (3, 0, -3, 0)[t % 4]
                return x, y
    if t < FLY - 4: return HEAD[0] + (0, 4, 0, -4)[(t // 2) % 4], HEAD[1]
    if t < TR0: k = ease((t - FLY + 4) / (TR0 - FLY + 4)); e = cellpos(ST[0]); return lerp(HEAD[0], e[0], k) - 190 * math.sin(k * math.pi), lerp(HEAD[1], e[1], k)
    if t < TR1: return cellpos(ST[ntr(t) - 1])
    if t < TOUT: return cellpos(ST[-1])
    k = ease((t - TOUT) / (N - TOUT)); e = cellpos(ST[-1]); return lerp(e[0], START[0], k), lerp(e[1], START[1], k ** 1.4)
def ntr(t): return max(1, min(len(ST), round(len(ST) * (t - TR0 + 1) / (TR1 - TR0))))
def dot_on(t): return t < FLASH or t >= TOUT

def glow_layer(pts, r, a, col=RED):
    """stepped glow, same look as the lamp halo painted in the plate"""
    im = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(im)
    for k in (1.0, .74, .5, .3):
        for (x, y) in pts:
            R = r * k / 4; d.ellipse((x / 4 - R, y / 4 - R, x / 4 + R, y / 4 + R), fill=int(a * (1.15 - k) ** 1.15))
    return im.resize((W, W), Image.NEAREST)
def add(fr, m, col):
    lay = Image.merge('RGB', [m.point(lambda v, c=c: v * c // 255) for c in col]); return ImageChops.add(fr.convert('RGB'), lay).convert('RGBA')
def pxdisc(d, x, y, r, c, u=5):
    n = int(r // u) + 1
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            if math.hypot(i, j) * u <= r: d.rectangle((x + i * u - u // 2, y + j * u - u // 2, x + i * u + u // 2, y + j * u + u // 2), fill=c)
def draw_dot(fr, t, floor):
    x, y = dotpos(t); x, y = round(x), round(y); d = ImageDraw.Draw(fr)
    for b in (() if TR0 <= t < TR1 else (3, 2, 1)):                                                                 # streak behind a moving dot
        if t - b >= 0:
            q = dotpos(t - b)
            if math.hypot(q[0] - x, q[1] - y) > 24:
                for s in range(6):
                    p = dotpos(t - b); n = dotpos(t - b + 1); k = s / 6; pxdisc(d, round(lerp(p[0], n[0], k)), round(lerp(p[1], n[1], k)), 11 - 3 * b, [(255, 60, 60), (190, 24, 40), (120, 14, 34)][b - 1])
    r = 17 + (t % 2) * 2; pxdisc(d, x, y, r, RED); pxdisc(d, x, y, 10, (255, 150, 140)); pxdisc(d, x, y, 5, WHT)

BANG = ['.XXXX.', '.XXXX.', '.XXXX.', '..XX..', '..XX..', '......', '..XX..', '..XX..']
def bang(fr, x, y, k):
    u = 7; h = [3, 9, 8, 7][min(3, k)]; d = ImageDraw.Draw(fr)
    for off, col in ((5, (6, 6, 10)), (0, YEL)):
        for j, r in enumerate(BANG):
            for i, c in enumerate(r):
                if c == 'X': X = x + (i - 3) * u; Y = y + (j - 8) * h; d.rectangle((X - off, Y - off, X + u - 1 + off, Y + h - 1 + off), fill=col)
rc = random.Random(41)
PUFF = [(rc.uniform(0, 2 * math.pi), rc.uniform(.25, 1), rc.uniform(60, 105), rc.uniform(0, 6)) for _ in range(26)]
def cloud(fr, t):
    """cartoon brawl cloud on a 5 px grid, lit warm on the lamp side"""
    k = t - HIT; grow = min(1, (k + 2) / 4); gone = max(0, (t - (POOF - 8)) / 8); n = W // 5
    if gone >= 1: return
    im = Image.new('L', (n, n), 0); cx, cy = 512, 780; pts = []
    for (an, ra, r, ph) in PUFF:
        an2 = an + k * .22; wob = 1 + .12 * math.sin(k * 1.3 + ph); spread = 1 + gone * .7
        x = cx + math.cos(an2) * ra * 235 * grow * spread; y = cy + math.sin(an2) * ra * 120 * grow * spread - gone * 40; pts.append((x, y, r * wob * grow * (1 - gone)))
    pts.append((cx, cy, 150 * grow * (1 - gone) ** 2))
    def layer(dx, dy, sc):
        m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m)
        for (x, y, r) in pts:
            q = r * sc / 5
            if q >= 1: d.ellipse(((x + dx) / 5 - q, (y + dy) / 5 - q, (x + dx) / 5 + q, (y + dy) / 5 + q), fill=255)
        return m
    for m, col in ((layer(0, 0, 1.09), (10, 12, 26)), (layer(0, 0, 1), (104, 116, 158)), (layer(-9, -12, .84), (176, 186, 216)), (layer(-20, -24, .60), (240, 236, 226))):
        fr.paste(col + (255,), (0, 0), m.resize((n * 5, n * 5), Image.NEAREST).crop((0, 0, W, W)))
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(5 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)): d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
CCOL = [GOLD, YEL, TEAL, RED, WHT]
CONF = [(rc.uniform(0, W), rc.uniform(-380, 0), rc.choice(CCOL), rc.uniform(33, 42), rc.uniform(-2, 2), rc.choice([(10, 20), (15, 10), (10, 10)])) for _ in range(80)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)
def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))

def cats(fr, t, P):
    dot = dotpos(t); pw = P; order = ['03', '25', '05']
    for pid in order:
        hx, hy = HOME[pid]; x, feet, z, sq, rot = hx, hy, 0, 1.0, 0; tgt = dot; side = {'03': -1, '05': 0, '25': 1}[pid]
        if pid == '05':
            if POUNCE - 6 <= t < POUNCE: sq = (.96, .92, .88, .86, .87, .86)[t - POUNCE + 6]; x += (0, 5, -5, 5, -5, 0)[t - POUNCE + 6]
            if POUNCE <= t < LAND: k = (t - POUNCE + 1) / (LAND - POUNCE); z = 170 * math.sin(k * math.pi); x += 60 * math.sin(k * math.pi); rot = -13 * math.sin(k * math.pi); sq = 1.06 if k < .5 else 1.0
            if LAND <= t < LAND + 4: sq = (.84, .92, 1.03, 1.0)[t - LAND]
            if LAND <= t < NOTICE: tgt = [(200, 990), (840, 990), (512, 990)][((t - LAND) // 3) % 3]    # where did it go?
            elif t < HIT and t >= NOTICE: tgt = [(150, 720), (870, 720)][((t - NOTICE) // 4) % 2]        # why is everyone staring
        else:
            if LAND <= t < NOTICE - 2: tgt = (640, 952)
            if NOTICE <= t < NOTICE + 5: z = (14, 26, 20, 8, 0)[t - NOTICE]
            if LEAP - 5 <= t < LEAP: sq = (.95, .9, .87, .86, .86)[t - LEAP + 5]; x += (5, -5)[t % 2]
            if LEAP <= t < HIT + 2: k = min(1, (t - LEAP + 1) / (HIT - LEAP)); x = lerp(hx, 512 + side * 95, k); feet = lerp(hy, 900, k); z = 210 * math.sin(k * math.pi * .82); rot = side * 16 * math.sin(k * math.pi)
        if HIT + 2 <= t < POOF - 7: continue
        if POOF - 7 <= t < POOF + 1 and pid != '05':
            k = ease((t - POOF + 7) / 7); x = lerp(512 + side * 120, hx, k); z = 90 * math.sin(k * math.pi); rot = -side * 10 * math.sin(k * math.pi)
        if TDONE <= t < TOUT:
            tgt = (512 + (-140, 0, 140, 0)[((t - TDONE) // 7) % 4], 200); u = (t - TDONE + {'03': 0, '05': 4, '25': 8}[pid]) % 12
            if u < 6 and t < TOUT - 6: z = (16, 34, 42, 34, 16, 0)[u]
        put_cat(fr, pid, x, feet, look(pid, x, feet, *tgt), dot, pw, max(0, z), sq, rot, rim=(300 if t < LAND else 210) if t < TR0 else 900)
        if pid != '05' and NOTICE <= t < NOTICE + 9: bang(fr, round(x + 6), round(hy - 312 - z), t - NOTICE)

rs = random.Random(7)
SPK = [(TDONE + j * 1.7, rs.choice([rs.uniform(30, 120), rs.uniform(905, 990)]), rs.uniform(90, 320)) for j in range(16)]
def render(t):
    fr = ROOM.copy(); dx, dy = dotpos(t); on = dot_on(t); tr = TR0 <= t < FLASH
    if tr: fr = add(fr, glow_layer([cellpos(c) for c in ST[:ntr(t)][::3]], 170, 70), RED)
    if on and not (LAND <= t < FLY): fr = add(fr, glow_layer([(dx, dy)], 150, 150), RED)
    if FLASH <= t < TOUT: fr = add(fr, glow_layer([(300, 190), (512, 190), (720, 190)], 420, 26), (255, 150, 30))
    dn = on and dy > 925 or (t < POUNCE)
    if on and t < LAND: draw_dot(fr, t, True)
    cats(fr, t, (.75 if on else 0) if t < TR0 or t >= TOUT else (.4 if tr else 0))
    if LAND <= t < HIT + 2: fr = add(fr, glow_layer([(dx, dy)], 95, 130), RED); draw_dot(fr, t, False)
    if HIT <= t < POOF:
        k = t - HIT
        if HIT + 2 <= t < POOF - 7:                                                      # bits of cat flying out of the brawl
            q = (t - HIT) // 3
            for j, (pid, bx, by) in enumerate((('25', 330, 800), ('05', 520, 735), ('03', 700, 800))):
                bx2 = (330, 520, 700)[(j + q) % 3]; by2 = (800, 730, 800)[(j + q) % 3]; w = (t % 3) * 8
                sp = lit(cell(pid, 3, (q + j) % 4), 512, (0, 0), 0, 1).rotate(((bx2 < 500) - (bx2 > 600)) * 38 + (-10, 10)[(t // 2 + j) % 2], Image.NEAREST, expand=True)
                fr.alpha_composite(sp, (bx2 - sp.width // 2, by2 - sp.height // 2 - 60 - w))
        cloud(fr, t)
        if t < POOF - 6:
            for i in range(7):
                an = i * .9 + k * .5; spark(fr, int(512 + math.cos(an) * 345), int(770 + math.sin(an) * 175), (.8, 1.3, 1.6, 1.1)[(k + i) % 4], [YEL, WHT, RED][i % 3])
    if FLY - 4 <= t < TR0: draw_dot(fr, t, False)
    if tr:
        d = ImageDraw.Draw(fr); n = ntr(t); lit_ = ST[:n]
        for (x, y) in lit_: d.rectangle((X0 + x * U - 5, Y0 + y * U - 5, X0 + x * U + U + 4, Y0 + y * U + U + 4), fill=(120, 10, 30))
        for i, (x, y) in enumerate(lit_): d.rectangle((X0 + x * U, Y0 + y * U, X0 + x * U + U - 1, Y0 + y * U + U - 1), fill=(255, 205, 190) if n - i < 5 else RED)
        if t < TR1: draw_dot(fr, t, False)
        elif t % 2: 
            for (x, y) in lit_: d.rectangle((X0 + x * U, Y0 + y * U, X0 + x * U + U - 1, Y0 + y * U + U - 1), fill=(255, 205, 190))
    if FLASH <= t:
        confetti(fr, t - FLASH)
        if t < TOUT: fr.alpha_composite(TITLE, (W // 2 - TITLE.width // 2, TITLE_Y - TITLE.height // 2 + (0 if t > FLASH + 2 else (-14, 8, -3)[t - FLASH])))
        elif t - TOUT - int((NSTRIP - 1) * .35) < 2: title_flip(fr, t - TOUT, out=True)
        if FLASH + 3 <= t < TOUT + 1: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
        for (s, x, y) in SPK:
            if 0 <= t - s < 8 and t < TOUT: spark(fr, int(x), int(y), [.4, .6, .8, 1, 1, .8, .6, .4][int(t - s)], YEL)

    if t >= TOUT: draw_dot(fr, t, False)
    for t0 in (LAND, HIT, FLASH):
        if 0 <= t - t0 < 5: s = 1 if t0 != LAND else .5; fr = roll(fr, [(round(a * s), round(b * s)) for a, b in ((0, 14), (9, -7), (-7, 4), (4, -2), (0, 0))][t - t0])
    fr.alpha_composite(MARK, (20, 18))
    fl = {HIT: .45, HIT + 1: .15, FLASH: .7, FLASH + 1: .3, FLASH + 2: .1}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return fr.convert('RGB')

def encode(raw, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=area,' if size != W else ''
    inp = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{W}', '-framerate', str(FPS), '-i', '-']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], input=raw, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], input=raw, check=True); os.remove(pal)
def contact(fs, path):
    th = [render(f).resize((480, 480), Image.LANCZOS) for f in fs]; cs = Image.new('RGB', (1920, 480 * ((len(th) + 3) // 4)))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 480, (i // 4) * 480))
    cs.save(path)
if __name__ == '__main__':
    B = HERE + '/weirdcats-41m-laser'
    if 'contact' in sys.argv: contact([int(x) for x in sys.argv[2].split(',')], B + '-contact.png'); sys.exit()
    raw = b''.join(render(t).tobytes() for t in range(N))
    for tag, sz, mc in (('-x640', 640, 112), ('-x', 720, 112), ('-1024', 1024, 160)):
        encode(raw, B + tag + '.gif', sz, mc); print(tag, round(os.path.getsize(B + tag + '.gif') / 1e6, 2), 'MB')
