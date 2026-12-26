#!/usr/bin/env python3
# Weird Cursor v3 - "day one with a new cursor" (story video). Pure PIL render -> ffmpeg.
import json, math, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W = H = 1080; FPS = 30
BPM = 140; B = 60 / BPM
OUT = '/home/user/vid6'
F_ANTON = '/tmp/fonts/anton.ttf'; F_SILK = '/tmp/fonts/silk.ttf'; F_SILKB = '/tmp/fonts/silkb.ttf'
PACK = json.load(open('/home/user/pack/pack.json')); CLIPS = PACK['clips']
SHEETS = {c: Image.open(f'/home/user/pack/{c}.png').convert('RGBA') for c in ['beanie', 'rusty', 'glitch']}
BG = (12, 13, 15); PAPER = (236, 234, 226); INK = (16, 17, 20)
YEL = (255, 225, 74); RED = (255, 70, 70); CYAN = (60, 210, 255); GREEN = (80, 220, 120)
RAINBOW = [(255, 70, 70), (255, 150, 50), (255, 225, 74), (80, 220, 120), (60, 210, 255), (70, 120, 255), (255, 90, 170)]

# ---------------------------------------------------------------- timeline (beats)
SC = [('intro', 0, 5), ('demo', 5, 25), ('s1', 25, 40), ('s2', 40, 52), ('s3', 52, 64), ('s4', 64, 76), ('s5', 76, 88), ('s6', 88, 95), ('outro', 95, 107)]
T0 = {n: a * B for n, a, b in SC}; T1 = {n: b * B for n, a, b in SC}
TOTAL = SC[-1][2] * B
EV = []   # sfx events (abs time, kind)
CAP = []  # captions (abs t, dur, text, color)
STAMP = []  # (abs t, text, color)
def ev(sc, u, k): EV.append({'t': T0[sc] + u, 'k': k})
def cap(sc, u, dur, text, col=(255, 255, 255)): CAP.append({'t': T0[sc] + u, 'dur': dur, 'text': text, 'col': col})
def stamp(sc, u, text, col=YEL): STAMP.append({'t': T0[sc] + u, 'text': text, 'col': col})

# ---------------------------------------------------------------- helpers
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]
def silk(size, bold=False): return font(F_SILKB if bold else F_SILK, size)
def px(d, xy, txt, size, fill=INK, bold=False, anchor='la'):
    d.fontmode = '1'; d.text(xy, txt, font=silk(size, bold), fill=fill, anchor=anchor)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def smooth(k): k = clamp(k); return k * k * (3 - 2 * k)
def lerp(a, b, k): return a + (b - a) * k

_sc = {}
def frame(who, row, fi, s=3, flip=False):
    k = (who, row, fi, s, flip)
    if k not in _sc:
        im = SHEETS[who].crop((fi * 200, row * 200, fi * 200 + 200, row * 200 + 200))
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        _sc[k] = im.resize((200 * s, 200 * s), Image.NEAREST)
    return _sc[k]
REC = {}
def cat(im, who, clip, t, x, y, s=3, flip=False, d=0, fps=None, fi=None, loop=None, crop=None):
    c = CLIPS[clip]; fps = fps or c['fps']
    REC['last'] = (x, y)
    if fi is None:
        fi = int(max(0, t) * fps)
        fi = fi % 8 if (c.get('loop') if loop is None else loop) else min(7, fi)
    row = c['row'] + (d if c.get('dirs') else 0)
    fr = frame(who, row, fi, s, flip)
    ox, oy = round(x - 100 * s), round(y - 184 * s)
    if crop:  # crop in frame coords (x0,y0,x1,y1)
        x0, y0, x1, y1 = [v * s for v in crop]; fr = fr.crop((x0, y0, x1, y1)); ox += x0; oy += y0
    im.alpha_composite(fr, (ox, oy)) if 0 <= ox and 0 <= oy and ox + fr.width <= W and oy + fr.height <= H else paste_clip(im, fr, ox, oy)
def paste_clip(im, fr, ox, oy):
    x0, y0 = max(0, -ox), max(0, -oy); x1, y1 = min(fr.width, W - ox), min(fr.height, H - oy)
    if x1 <= x0 or y1 <= y0: return
    im.alpha_composite(fr.crop((x0, y0, x1, y1)), (ox + x0, oy + y0))
def dir_of(vx, vy):
    return (2 - round(math.degrees(math.atan2(vy, vx)) / 45)) % 8
def path(keys, t):
    if t <= keys[0][0]: return keys[0][1], keys[0][2]
    for (ta, xa, ya), (tb, xb, yb) in zip(keys, keys[1:]):
        if t <= tb:
            k = smooth((t - ta) / (tb - ta)); return lerp(xa, xb, k), lerp(ya, yb, k)
    return keys[-1][1], keys[-1][2]
def mover(im, who, keys, t, s=3, runspeed=420):
    x, y = path(keys, t); x2, y2 = path(keys, t + 0.03); vx, vy = (x2 - x) / 0.03, (y2 - y) / 0.03
    sp = math.hypot(vx, vy)
    if sp < 25: cat(im, who, 'idle', t, x, y, s, d=mover.last.get(who, 0)); return x, y
    d = dir_of(vx, vy); mover.last[who] = d
    cat(im, who, 'run' if sp > runspeed else 'walk', t, x, y, s, d=d); return x, y
mover.last = {}

# ---------------------------------------------------------------- desktop chrome
def wallpaper():
    im = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    for y in range(18, H, 36):
        for x in range(18, W, 36): d.rectangle((x, y, x + 2, y + 2), fill=(30, 32, 37))
    return im
WALL = wallpaper()
def rainbow(d, x, y, w, h=4):
    n = len(RAINBOW)
    for i, c in enumerate(RAINBOW): d.rectangle((x + w * i // n, y, x + w * (i + 1) // n - 1, y + h - 1), fill=c)
WX, WY, WW, WH = 70, 372, 940, 612; BODY_Y = WY + 48
def window(d, title, x=WX, y=WY, w=WW, h=WH, body=PAPER):
    d.rectangle((x + 10, y + 10, x + w + 10, y + h + 10), fill=(0, 0, 0))
    d.rectangle((x, y, x + w, y + h), fill=(70, 74, 84))
    d.rectangle((x + 4, y + 4, x + w - 4, y + 47), fill=(30, 32, 38))
    rainbow(d, x + 4, y + 4, w - 7)
    px(d, (x + 18, y + 13), title, 24, (255, 255, 255), True)
    d.rectangle((x + w - 40, y + 14, x + w - 16, y + 38), fill=RED); px(d, (x + w - 28, y + 25), 'X', 16, (255, 255, 255), True, 'mm')
    d.rectangle((x + 4, y + 48, x + w - 4, y + h - 4), fill=body)
def button(d, box, label, fill=YEL, size=40, fg=INK):
    x0, y0, x1, y1 = box
    d.rectangle((x0 + 6, y0 + 6, x1 + 6, y1 + 6), fill=(0, 0, 0)); d.rectangle(box, fill=INK); d.rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), fill=fill)
    px(d, ((x0 + x1) // 2, (y0 + y1) // 2 - 2), label, size, fg, True, 'mm')
_dc = {}
def dialog_img(title, lines, buttons, w=640, h=280):
    k = (title, tuple(map(tuple, lines)), tuple(buttons), w, h)
    if k in _dc: return _dc[k]
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    window(d, title, 0, 0, w, h, body=(250, 249, 244))
    d.rectangle((24, 70, 84, 130), fill=YEL); d.rectangle((24, 70, 84, 130), outline=INK, width=4); px(d, (54, 99), '!', 40, INK, True, 'mm')
    yy = 68
    for txt, col in lines:
        px(d, (108, yy), txt, 28, col, True); yy += 40
    n = len(buttons); bw = 220; gap = 30; x0 = (w - (n * bw + (n - 1) * gap)) // 2
    for i, bl in enumerate(buttons):
        button(d, (x0 + i * (bw + gap), h - 80, x0 + i * (bw + gap) + bw, h - 24), bl, YEL if i == 0 else CYAN, 28)
    _dc[k] = im; return im
def slam_paste(im, layer, cx, cy, age, rot=0):
    s = 1 + 0.4 * max(0, 1 - age / 0.14) ** 2
    L = layer
    if s != 1: L = L.resize((round(L.width * s), round(L.height * s)), Image.NEAREST)
    if rot: L = L.rotate(rot, Image.NEAREST, expand=True)
    sh = round(math.sin(age * 90) * 8 * (1 - age / 0.25)) if age < 0.25 else 0
    paste_clip(im, L, round(cx - L.width / 2 + sh), round(cy - L.height / 2))
def icons(d):
    for i, (nm, col) in enumerate([('MEOW.TXT', (220, 220, 215)), ('TRASH', (120, 126, 140))]):
        x, y = 60 + i * 150, 902
    # (desktop icons live under the window; kept empty on purpose for a clean stage)
PROD = [(0, 100), (T0['s1'] + 11 * B, 100), (T0['s1'] + 11 * B + 0.3, 82), (T0['s2'] + 3 * B, 82), (T0['s2'] + 3 * B + 0.3, 61),
        (T0['s3'] + 3 * B, 61), (T0['s3'] + 9 * B + 0.3, 33), (T0['s4'] + 6 * B, 33), (T0['s4'] + 6 * B + 0.3, 9), (T0['s5'] + 8 * B, 9), (T0['s5'] + 8 * B + 0.2, 0), (99, 0)]
def prod_at(t):
    for (ta, va), (tb, vb) in zip(PROD, PROD[1:]):
        if t <= tb: return lerp(va, vb, clamp((t - ta) / max(1e-6, tb - ta)))
    return 0
def taskbar(d, t, clock, clock_col=(255, 255, 255)):
    d.rectangle((0, 1004, W, H), fill=(24, 26, 31)); rainbow(d, 0, 1004, W)
    px(d, (28, 1046), 'PRODUCTIVITY', 28, (200, 204, 212), True, 'lm')
    p = prod_at(t); x0, x1 = 300, 640
    d.rectangle((x0, 1026, x1, 1066), fill=INK); d.rectangle((x0, 1026, x1, 1066), outline=(90, 94, 104), width=4)
    col = GREEN if p > 50 else YEL if p > 20 else RED
    if p > 0: d.rectangle((x0 + 6, 1032, x0 + 6 + round((x1 - x0 - 12) * p / 100), 1060), fill=col)
    blink = p <= 0 and int(t * 4) % 2 == 0
    px(d, (660, 1046), f'{round(p)}%', 32, (RED if p <= 20 else (255, 255, 255)) if not blink else (120, 30, 30), True, 'lm')
    px(d, (W - 28, 1046), clock, 36, clock_col, True, 'rm')
def arrow(im, x, y, s=4):
    pts = [(0, 0), (0, 17), (4, 13), (7, 20), (10, 19), (7, 12), (12, 12)]
    d = ImageDraw.Draw(im)
    d.polygon([(x + px_ * s + 5, y + py * s + 5) for px_, py in pts], fill=(0, 0, 0))
    d.polygon([(x + px_ * s, y + py * s) for px_, py in pts], fill=(255, 255, 255)); d.line([(x + px_ * s, y + py * s) for px_, py in pts] + [(x, y)], fill=(0, 0, 0), width=4)
def textbars(d, x, y, rows, seed=1, col=(196, 194, 186), maxw=780):
    r = random.Random(seed)
    for i in range(rows):
        xx = x
        while xx < x + maxw - 120:
            w = r.randint(50, 170)
            if xx + w > x + maxw: break
            d.rectangle((xx, y + i * 34, xx + w, y + i * 34 + 14), fill=col); xx += w + 16

# ---------------------------------------------------------------- scenes
SEND = (720, 850, 960, 938)
def email(d, title='NEW MESSAGE', subject='SUBJECT: Q4 REPORT (FINAL)'):
    window(d, title)
    px(d, (104, 440), 'TO: THE BOSS', 28, INK, True); px(d, (104, 484), subject, 28, INK, True)
    d.rectangle((100, 530, 980, 533), fill=(170, 168, 160))
    textbars(d, 104, 560, 8, 3)

DLG_INSTALL = ('SYSTEM UPDATE', [('INSTALL WEIRD CURSOR?', INK), ('THIS CANNOT BE UNDONE.', (120, 120, 120))], ['YES', 'ALSO YES'])
def s_intro(im, u, t):
    d = ImageDraw.Draw(im); email(d); button(d, SEND, 'SEND')
    age = u - 0.3
    if age >= 0: slam_paste(im, dialog_img(*DLG_INSTALL), 540, 650, age)
    # arrow glides to YES (dialog button 1 centre ~ (415, 738))
    ax, ay = path([(0, 830, 900), (0.5, 800, 880), (1.5, 405, 742), (9, 405, 742)], u)
    if u > T1['intro'] - 0.09: ax += 3; ay += 3
    arrow(im, round(ax), round(ay))
    return '8:59 AM', (255, 255, 255)
ev('intro', 0.3, 'ding'); stamp('intro', 0.05, 'MONDAY, 8:59 AM')
for i in range(5): ev('intro', i * B, 'tick')

S1_KEYS = [(0, 405, 930), (1.15, 405, 930), (1.95, 860, 925), (2.75, 215, 945), (3.4, 520, 935), (4.2, 590, 925), (99, 590, 925)]
REJ = None
def rej_img():
    global REJ
    if REJ is None:
        im = Image.new('RGBA', (460, 124), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((4, 4, 455, 119), outline=(220, 40, 40), width=10)
        px(d, (230, 58), 'REJECTED', 64, (220, 40, 40), True, 'mm'); REJ = im.rotate(8, Image.NEAREST, expand=True)
    return REJ
def s1(im, u, t):
    d = ImageDraw.Draw(im); email(d)
    hit1, hit2 = 11 * B, 13 * B
    if u < hit1: button(d, SEND, 'SEND')
    else:
        k = clamp((u - hit1) / 0.12); sq = round(16 * (1 - k))
        button(d, (SEND[0], SEND[1] + sq, SEND[2], SEND[3]), 'NOPE', RED, 40, (255, 255, 255))
    if u >= hit2: slam_paste(im, rej_img(), 300, 650, u - hit2)
    if u < 0.5:  # dialog knocked away + poof
        k = u / 0.5; L = dialog_img(*DLG_INSTALL).rotate(-40 * k, Image.NEAREST, expand=True)
        paste_clip(im, L, round(540 - L.width / 2 + 500 * k), round(650 - L.height / 2 - 900 * k * k - 200 * k))
    if u < 1.15:
        drop = max(0, 1 - u / 0.18); cat(im, 'beanie', 'meow', u - 0.1, 405, 930 - round(drop * drop * 260))
        if u < 0.3:
            r = round(40 + u * 700); d.ellipse((405 - r, 820 - r, 405 + r, 820 + r), outline=(255, 255, 255), width=max(2, round(14 * (1 - u / 0.3))))
    elif u < hit1 - 0.4: mover(im, 'beanie', S1_KEYS, u)
    elif u < hit1 + 0.4: cat(im, 'beanie', 'leftPaw', u - (hit1 - 0.4), 590, 925)
    elif u < hit2 - 0.4: cat(im, 'beanie', 'idle', u, 590, 925, d=1)
    elif u < hit2 + 0.4: cat(im, 'beanie', 'bothPaws', u - (hit2 - 0.4), 590, 925)
    else: cat(im, 'beanie', 'idle', u, 590, 925, d=0)
    for h in (hit1, hit2):
        if 0 <= u - h < 0.2: star(d, 840, 880, u - h)
    return '9:00 AM', (255, 255, 255)
def star(d, x, y, age, n=8, col=(255, 255, 255)):
    r0 = 30 + age * 500; r1 = r0 + 50 * (1 - age / 0.2)
    for i in range(n):
        a = i * 2 * math.pi / n + 0.3
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1), fill=col, width=8)
ev('s1', 0, 'drop'); ev('s1', 0.02, 'poof'); ev('s1', 0.4, 'meow')
ev('s1', 11 * B, 'slap'); ev('s1', 13 * B, 'slam'); ev('s1', 1.2, 'whoosh'); ev('s1', 2.0, 'whoosh')
stamp('s1', 0.02, '9:00 AM')
cap('s1', 0.06, 2.1, 'I INSTALLED A NEW CURSOR.'); cap('s1', 2.2, 1.1, 'SO FAR, SO GOOD.')
cap('s1', 3.35, 2.2, 'THEN I TRIED TO HIT SEND.'); cap('s1', 13 * B + 0.06, 9, 'HE DISAGREED.', YEL)

TODO = ['[X] OPEN LAPTOP', '[ ] FINISH Q4 REPORT', '[ ] REPLY TO BOSS', '[ ] DRINK COFFEE', '[ ] PANIC', '[ ] BLAME THE CURSOR', '[ ] UPDATE RESUME', '[ ] CRY (OPTIONAL)', '[ ] ADOPT ANOTHER CAT']
def s2(im, u, t):
    d = ImageDraw.Draw(im); window(d, 'TODO.TXT')
    hit = 3 * B; roll0 = 5 * B
    scroll = 0 if u < roll0 else min(2.0, u - roll0) / 2.0 * 190
    for i, line in enumerate(TODO):
        y = 446 + i * 64 - scroll
        if y < BODY_Y + 6 or y > 930: continue
        col = INK
        if i == 0: col = (130, 130, 124)
        if i == 3 and u >= hit: line, col = '[X] SPILL COFFEE', (220, 40, 40)
        px(d, (104, round(y)), line, 32, col, True)
    X, Y = 700, 940; sig0 = hit - 5 / 7
    if u < sig0:
        cat(im, 'rusty', 'signature', 0, X, Y, fi=0, crop=(116, 140, 200, 200))
        x = lerp(-160, X, smooth(u / sig0)); cat(im, 'rusty', 'run', u, x, Y, d=2)
    elif u < roll0: cat(im, 'rusty', 'signature', u - sig0, X, Y, fps=7)
    else:
        cat(im, 'rusty', 'signature', 0, X, Y, fi=7, crop=(117, 140, 200, 200))
        v = u - roll0
        if v < 2.0: cat(im, 'rusty', 'roll', v, X - 20 - 260 * (v / 2.0), Y, fps=8, loop=True)
        else: cat(im, 'rusty', 'meow', v - 2.0, X - 280, Y, fps=8)
    if 0 <= u - hit < 0.2: star(d, X + 110, Y - 40, u - hit, col=CYAN)
    return '11:30 AM', (255, 255, 255)
ev('s2', 0, 'cut'); ev('s2', 3 * B - 0.12, 'slap'); ev('s2', 3 * B, 'mug'); ev('s2', 5 * B, 'roll'); ev('s2', 5 * B + 1.0, 'roll'); ev('s2', 5 * B + 2.35, 'meow')
stamp('s2', 0.02, '11:30 AM')
cap('s2', 0.06, 1.2, 'COFFEE BREAK.'); cap('s2', 3 * B + 0.05, 1.2, 'HE BROKE THE COFFEE.', YEL); cap('s2', 5 * B + 0.5, 9, 'I SCROLLED. HE ROLLED.')

S3_POS = [(300, 950), (790, 950), (420, 960), (720, 955), (540, 958)]
S3_R = random.Random(5); S3_NUM = [[f'{S3_R.randint(1, 98)},{S3_R.randint(100, 999)}' for c in range(5)] for r in range(6)]
def s3(im, u, t):
    d = ImageDraw.Draw(im); window(d, 'BUDGET.XLS', body=(214, 232, 214))
    van = [(2 * k + 3) * B for k in range(4)]  # vanish moments
    nv = sum(1 for v in van if u >= v)
    d.rectangle((74, 420, 1006, 492), fill=(150, 205, 160))
    if nv >= 3: px(d, (104, 456), 'TOTAL: 9 LIVES', 44, (200, 30, 30), True, 'lm')
    else: px(d, (104, 456), 'TOTAL: $48,200', 44, INK, True, 'lm')
    cw, ch = 932 / 5, 81
    for r in range(6):
        for c in range(5):
            x0, y0 = 74 + c * cw, 494 + r * ch; cx, cy = x0 + cw / 2, y0 + ch / 2
            bad = nv >= 4 or any(math.hypot(cx - S3_POS[k][0], cy - (S3_POS[k][1] - 170)) < 250 for k in range(nv))
            if bad: d.rectangle((x0, y0, x0 + cw, y0 + ch), fill=(255, 214, 214))
            d.rectangle((x0, y0, x0 + cw, y0 + ch), outline=(120, 150, 125), width=2)
            px(d, (cx, cy), '#MEOW!' if bad else S3_NUM[r][c], 26, (200, 30, 30) if bad else (40, 60, 45), True, 'mm')
    FP = 9
    k = None
    for i, v in enumerate(van):
        if v - 5 / FP <= u < v + 3 / FP: k = i
    if k is None:
        i = nv; x, y = S3_POS[i]; cat(im, 'glitch', 'idle' if nv < 4 else 'purrTurn', u if nv < 4 else u - van[3] - 3 / FP, x, y, d=0)
    else:
        fi = int((u - (van[k] - 5 / FP)) * FP); x, y = S3_POS[k] if fi <= 5 else S3_POS[k + 1]
        cat(im, 'glitch', 'signature', 0, x, y, fi=min(7, fi))
        if fi in (4, 5):  # extra pixel sparks where he was / will be
            rr = random.Random(int(u * 30))
            for px_, py_ in (S3_POS[k], S3_POS[k + 1]):
                for _ in range(14):
                    xx, yy = px_ + rr.randint(-150, 150), py_ - rr.randint(0, 330); w = rr.randint(20, 90)
                    d.rectangle((xx, yy, xx + w, yy + 8), fill=rr.choice([CYAN, RED, (255, 255, 255)]))
    return '2:00 PM', (255, 255, 255)
ev('s3', 0, 'cut')
for k in range(4): ev('s3', (2 * k + 3) * B - 0.12, 'zap')
ev('s3', 9 * B + 0.5, 'purr')
stamp('s3', 0.02, '2:00 PM')
cap('s3', 0.06, 7 * B - 0.1, 'HE FIXED THE BUDGET.'); cap('s3', 7 * B + 0.05, 9, 'ACCOUNTING HAS QUESTIONS.', YEL)

DLG_HR = ('HR NOTICE', [('A COMPLAINT WAS FILED', INK), ('AGAINST YOU.', INK), ('FILED BY: YOUR CURSOR', (220, 40, 40))], ["I'M SORRY"])
def s4(im, u, t):
    d = ImageDraw.Draw(im); window(d, 'SEARCH')
    d.rectangle((104, 446, 976, 512), fill=(255, 255, 255)); d.rectangle((104, 446, 976, 512), outline=INK, width=4)
    q = 'HOW TO REMOVE CAT FROM CURSOR'; px(d, (124, 479), q, 28, INK, True, 'lm')
    px(d, (104, 540), '0 RESULTS.', 40, INK, True); px(d, (104, 600), 'DID YOU MEAN: GIVE UP?', 28, (40, 90, 220), True)
    X, Y = 540, 972; sh0, sh1 = 1 * B, 3.5 * B; dlg = 6 * B
    if u >= dlg: slam_paste(im, dialog_img(*DLG_HR, h=290), 540, 512, u - dlg)
    if u < sh0: cat(im, 'beanie', 'idle', u, X, Y, d=0)
    elif u < sh1:
        ph = (u - sh0) * 2 * math.pi * 4.67; x = X + 190 * math.sin(ph) * min(1, (u - sh0) / 0.15)
        cat(im, 'beanie', 'run', u * 1.6, x, Y, d=2 if math.cos(ph) > 0 else 6)
        for i in range(3):  # speed lines
            yy = Y - 80 - i * 90; d.rectangle((x - math.copysign(260, math.cos(ph)) - 60, yy, x - math.copysign(260, math.cos(ph)) + 60, yy + 8), fill=(150, 148, 140))
    elif u < sh1 + 1.0: cat(im, 'beanie', 'spinFall', u - sh1, X, Y, fps=8)
    else: cat(im, 'beanie', 'spinFall', 0, X, Y, fi=[5, 6, 7, 6][int((u - sh1 - 1.0) * 4) % 4])
    return '3:30 PM', (255, 255, 255)
ev('s4', 0, 'cut')
for i in range(5): ev('s4', 1 * B + i * 0.214, 'whoosh')
ev('s4', 3.5 * B, 'crash'); ev('s4', 3.5 * B + 0.62, 'thud'); ev('s4', 6 * B, 'ding'); ev('s4', 6 * B + 0.9, 'meow_sad')
stamp('s4', 0.02, '3:30 PM')
cap('s4', 0.06, 6 * B - 0.15, 'I TRIED SHAKING HIM OFF.'); cap('s4', 6 * B + 0.1, 9, 'HE FILED A COMPLAINT.', YEL)

SEND2 = (150, 852, 736, 962)
def s5_base(im, u, t, flip_t):
    d = ImageDraw.Draw(im); email(d, 'Q4 REPORT (FINAL_V7)', 'SUBJECT: Q4 REPORT (REALLY FINAL)')
    late = u >= flip_t
    if late or int(u * 3) % 2 == 0:
        d.rectangle((700, 436, 976, 506), fill=(220, 40, 40)); px(d, (838, 470), 'OVERDUE' if late else 'DUE 5:00 PM', 28, (255, 255, 255), True, 'mm')
    button(d, SEND2, '', GREEN); px(d, (190, 905), 'SEND', 48, INK, True, 'lm')
    return d
def zzz(d, x, y, u):
    for i in range(3):
        k = ((u * 0.55 + i / 3) % 1); a = math.sin(k * math.pi)
        if a < 0.15: continue
        px(d, (x + k * 110 + math.sin(k * 9) * 10, y - k * 150), 'Z', [28, 40, 52][min(2, int(k * 3))], INK if a > 0.5 else (120, 120, 116), True, 'mm')
BX, BY = 550, 950
def beanie_s5(im, d, u):
    w1, sig, lie, slp = 0.25, 3 * B, 3 * B + 8 / 7, 8 * B
    if u < sig: mover(im, 'beanie', [(0, 150, 940), (w1, 150, 940), (sig - 0.05, BX, BY), (99, BX, BY)], u, runspeed=9999)
    elif u < lie: cat(im, 'beanie', 'signature', u - sig, BX, BY, fps=7)
    elif u < slp: cat(im, 'beanie', 'lieDown', u - lie, BX, BY, fps=8 / (slp - lie))
    else: cat(im, 'beanie', 'sleep', u - slp, BX, BY, fps=3); zzz(d, BX + 150, BY - 250, u)
def s5(im, u, t):
    d = s5_base(im, u, t, 8 * B); beanie_s5(im, d, u)
    return ('5:00 PM', RED) if u >= 8 * B else ('4:59 PM', (255, 255, 255))
ev('s5', 0, 'cut'); ev('s5', 3 * B + 0.5, 'hat'); ev('s5', 8 * B, 'stop'); ev('s5', 8 * B + 0.5, 'snore'); ev('s5', 8 * B + 1.25, 'snore')
for i in range(8): ev('s5', i * B, 'tock')
stamp('s5', 0.02, '4:59 PM'); stamp('s5', 8 * B, '5:00 PM', RED)
cap('s5', 0.06, 8 * B - 0.15, 'ONE CLICK FROM DONE.'); cap('s5', 8 * B + 0.12, 9, 'HE CLOCKED OUT.', YEL)

DLG_UN = ('ARE YOU SURE?', [('UNINSTALL WEIRD CURSOR?', INK), ('THE CURSOR SAYS NO.', (120, 120, 120))], ['NO', 'ALSO NO'])
def s6(im, u, t):
    d = s5_base(im, 99, t, 0)
    hit = 3 * B; pre = 2 * B; DX, DY = 540, 522
    if u < hit: slam_paste(im, dialog_img(*DLG_UN), DX, DY, u)
    else:
        v = u - hit; L = dialog_img(*DLG_UN); hw = L.width // 2
        for sgn, half in ((-1, L.crop((0, 0, hw, L.height))), (1, L.crop((hw, 0, L.width, L.height)))):
            hf = half.rotate(-sgn * 260 * v, Image.NEAREST, expand=True)
            paste_clip(im, hf, round(DX + sgn * (hw / 2 + 900 * v) - hf.width / 2), round(DY - 1500 * v + 2600 * v * v - hf.height / 2))
        if v < 0.2: star(d, DX, DY, v, 12)
    cat(im, 'beanie', 'sleep', u, BX, BY, fps=3); zzz(d, BX + 150, BY - 250, u + 2)
    RX, GX, Y = 180, 912, 968
    if u < pre - 0.4:
        k = smooth((u - 0.1) / (pre - 0.5)); cat(im, 'rusty', 'run', u, lerp(-170, RX, k), Y, d=2); cat(im, 'glitch', 'run', u, lerp(1250, GX, k), Y, d=6)
    elif u < hit + 0.4:
        cat(im, 'rusty', 'bothPaws', u - (hit - 0.4), RX, Y); cat(im, 'glitch', 'bothPaws', u - (hit - 0.4), GX, Y, flip=True)
    else:
        v = u - hit - 0.4; cat(im, 'rusty', 'purrTurn', v, RX, Y, fps=7, loop=True); cat(im, 'glitch', 'meow', v, GX, Y, flip=True, fps=7, loop=True)
    return '5:00 PM', RED
ev('s6', 0, 'ding'); ev('s6', 0.15, 'whoosh'); ev('s6', 3 * B, 'smash'); ev('s6', 3 * B, 'drop2'); ev('s6', 3 * B + 0.75, 'meow'); ev('s6', 0.9, 'snore');
stamp('s6', 0, '5:00 PM', RED)
cap('s6', 0.06, 3 * B - 0.1, 'SO I TRIED TO UNINSTALL.'); cap('s6', 3 * B + 0.06, 2 * B - 0.06, 'WORK DONE: 0.'); cap('s6', 5 * B, 9, 'REGRETS: ALSO 0.', YEL)

# ---------------------------------------------------------------- v5: real desktop demo (captured from the real engine in a browser)
DESK_N = 257
_dk = {}
MON = (40, 318, 1040, 881)  # screen area 1000x563
DK_K = [(0, 640, 470), (0.3, 640, 470), (1.25, 1205, 95), (1.6, 1214, 82), (2.9, 1214, 82), (3.55, 700, 330), (99, 700, 345)]
def _dkcam():
    cam = []; cx, cy = 640, 360
    for i in range(DESK_N):
        t = i / FPS; px_, py_ = path(DK_K, t)
        z = 1.0 if t < 0.6 else 1.0 + 0.45 * smooth((t - 0.6) / 0.8)
        cx += (px_ - cx) * 0.08; cy += (py_ - cy) * 0.08
        w, h = 1280 / z, 720 / z
        x0 = clamp(cx - w / 2, 0, 1280 - w); y0 = clamp(cy - h / 2, 0, 720 - h)
        if z == 1.0: x0, y0 = 0, 0
        cam.append((x0, y0, x0 + w, y0 + h))
    return cam
DK_CAM = _dkcam()
def desk_frame(i):
    i = max(0, min(DESK_N - 1, i))
    if i not in _dk:
        if len(_dk) > 4: _dk.clear()
        im = Image.open(f'/home/user/vid5/deskmac/f{i:04d}.jpg').convert('RGB')
        _dk[i] = im.resize((MON[2] - MON[0], MON[3] - MON[1]), Image.LANCZOS, box=DK_CAM[i])
    return _dk[i]
def demo(im, u, t):
    im.paste(BG + (255,), (0, 0, W, H)); d = ImageDraw.Draw(im)
    for y in range(18, H, 36):
        for x in range(18, W, 36): d.rectangle((x, y, x + 2, y + 2), fill=(30, 32, 37))
    x0, y0, x1, y1 = MON
    d.rounded_rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 30), 14, fill=(26, 28, 33), outline=(60, 63, 70), width=3)
    d.rectangle((W // 2 - 70, y1 + 30, W // 2 + 70, y1 + 110), fill=(34, 36, 42)); d.rounded_rectangle((W // 2 - 190, y1 + 104, W // 2 + 190, y1 + 124), 8, fill=(44, 46, 53))
    im.paste(desk_frame(int(u * FPS)), (x0, y0))
    return None, None
ev('demo', 0, 'cut'); ev('demo', 2.3, 'slap'); ev('demo', 2.5, 'slap'); ev('demo', 4.75, 'slap'); ev('demo', 5.4, 'roll'); ev('demo', 6.0, 'roll')
ev('demo', 6.6, 'whoosh'); ev('demo', 6.9, 'whoosh'); ev('demo', 7.2, 'whoosh'); ev('demo', 7.6, 'meow')
stamp('demo', 0.02, 'HOW IT WORKS')
cap('demo', 0.06, 1.2, 'THIS IS WEIRD CURSOR.'); cap('demo', 1.3, 0.95, 'A CAT THAT FOLLOWS YOUR MOUSE.')
cap('demo', 2.3, 2.3, 'CLICK. IT SLAPS.'); cap('demo', 4.72, 0.65, 'RIGHT CLICK. OTHER PAW.'); cap('demo', 5.4, 1.15, 'SCROLL. IT ROLLS.'); cap('demo', 6.6, 9, 'SHAKE IT. DIZZY CAT.', YEL)

LOGO = Image.open('/tmp/vid/logo.png').convert('RGBA')
def logo_w(w): return LOGO.resize((w, round(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_S, LOGO_B = logo_w(270), logo_w(440)
OUT_SEQ = {'beanie': [('idle', 1.0), ('signature', 8 / 7), ('idle', 0.6), ('meow', 8 / 7), ('idle', 0.5), ('signature', 8 / 7), ('idle', 9)],
           'rusty': [('meow', 8 / 7), ('idle', 0.8), ('bothPaws', 0.8), ('idle', 0.5), ('purrTurn', 8 / 7), ('idle', 0.4), ('meow', 8 / 7), ('idle', 9)],
           'glitch': [('idle', 0.7), ('signature', 8 / 7), ('idle', 0.5), ('bothPaws', 0.8), ('idle', 0.4), ('signature', 8 / 7), ('idle', 9)]}
def outro(im, u, t):
    im.paste(BG + (255,), (0, 0, W, H)); d = ImageDraw.Draw(im)
    for y in range(18, H, 36):
        for x in range(18, W, 36): d.rectangle((x, y, x + 2, y + 2), fill=(30, 32, 37))
    im.alpha_composite(LOGO_B, (W // 2 - LOGO_B.width // 2, 30))
    window(d, 'COWORKERS.PNG', 70, 150, 940, 444)
    for i, who in enumerate(['rusty', 'beanie', 'glitch']):
        v = u - 0.08 * i; x = 215 + i * 325; drop = max(0, 1 - v / 0.2); y = 574 - round(drop * drop * 200)
        if v < 0: continue
        for clip, dur in OUT_SEQ[who]:
            if v < dur:
                cat(im, who, clip, v, x, y, d=0, fps=(8 / dur if clip not in ('idle',) else None)); break
            v -= dur
    slam(im, 'WEIRD CURSOR', 150, W / 2, 695, u - 1 * B)
    slam(im, "THE WORST COWORKER YOU'LL EVER LOVE.", 58, W / 2, 818, u - 3 * B, fill=YEL)
    if u >= 5 * B:
        a = u - 5 * B
        px(d, (W // 2, 905), 'FREE APP FOR WINDOWS + MAC', 34, (255, 255, 255), True, 'mm')
        if a > 0.3:
            d.rectangle((W // 2 - 190, 946, W // 2 + 190, 1002), fill=CYAN); px(d, (W // 2, 972), 'COMING SOON', 34, INK, True, 'mm')
    return None, None
ev('outro', 0, 'cut'); ev('outro', B, 'thump'); ev('outro', 3 * B, 'thump'); ev('outro', 5 * B, 'tickhi'); ev('outro', 5 * B + 0.3, 'tickhi'); ev('outro', 0.3, 'meow'); ev('outro', 2.6, 'zap')

# ---------------------------------------------------------------- captions
_tc = {}
def text_img(txt, size, fill, fnt=F_ANTON, stroke=6):
    k = (txt, size, fill, fnt)
    if k in _tc: return _tc[k]
    f = font(fnt, size); bb = f.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(t).text((30 - bb[0], 30 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    halo = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(halo).text((30 - bb[0], 30 - bb[1]), txt, font=f, fill=(0, 0, 0, 170), stroke_width=stroke + 8, stroke_fill=(0, 0, 0, 170))
    halo = halo.resize((max(1, w // 4), max(1, h // 4))).filter(ImageFilter.GaussianBlur(3)).resize((w, h))
    halo.alpha_composite(t); _tc[k] = halo; return halo
def fit(txt, size, maxw=1000, fnt=F_ANTON):
    while font(fnt, size).getlength(txt) > maxw: size -= 2
    return size
def slam(base, txt, size, cx, cy, age, fill=(255, 255, 255), fnt=F_ANTON, dur=None):
    if age < 0 or (dur is not None and age > dur): return
    size = fit(txt, size, 1000, fnt); t = text_img(txt, size, fill, fnt)
    s = 1 + 0.55 * max(0, 1 - age / 0.16) ** 2
    if s != 1: t = t.resize((round(t.width * s), round(t.height * s)), Image.BILINEAR)
    sh = round(math.sin(age * 90) * 10 * (1 - age / 0.25)) if age < 0.25 else 0
    if dur is not None and age > dur - 0.12:
        a = max(0, (dur - age) / 0.12); t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a)))
    paste_clip(base, t, round(cx - t.width / 2 + sh), round(cy - t.height / 2))
CAP.sort(key=lambda c: c['t'])
for a, b in zip(CAP, CAP[1:]): a['dur'] = min(a['dur'], b['t'] - a['t'] - 0.03)
for c in CAP:  # captions never cross into the outro
    c['dur'] = min(c['dur'], T0['outro'] - c['t'])
STAMP.sort(key=lambda c: c['t'])
SHAKES = [T0['s1'], T0['s1'] + 11 * B, T0['s1'] + 13 * B, T0['s2'] + 3 * B, T0['s4'] + 3.5 * B + 0.62, T0['s4'] + 6 * B, T0['s6'], T0['s6'] + 3 * B, T0['outro'] + B]
FUNCS = {'intro': s_intro, 'demo': demo, 's1': s1, 's2': s2, 's3': s3, 's4': s4, 's5': s5, 's6': s6, 'outro': outro}


# ---------------------------------------------------------------- v4: the mouse pointer stays visible and leads; the cat follows it
LEAD = 12  # frames the pointer is ahead of the cat
OFF = (125, -250)
def ptr_override(name, u):
    if name == 's1':
        h1, h2 = 11 * B, 13 * B
        if h1 - 0.7 <= u < h2 + 0.6:
            dip = 3 if (0 <= u - h1 < 0.12 or 0 <= u - h2 < 0.12) else 0
            return 838 + dip, 880 + dip
    if name == 's5':
        sig = 3 * B
        if u >= sig + 0.3:
            k = int((u - sig - 0.3) * 4)  # keeps clicking SEND under the sleeping cat
            return 255 + (3 if k % 2 else 0), 900 + (3 if k % 2 else 0)
    if name == 's6':
        hit = 3 * B
        if u < hit:
            x, y = path([(0, 255, 900), (0.6, 420, 615), (9, 420, 615)], u); k = int(u * 6); return x + (3 if k % 2 and u > 0.7 else 0), y + (3 if k % 2 and u > 0.7 else 0)
        v = u - hit; return 420 + math.sin(v * 40) * 14 * max(0, 1 - v / 0.5), 615
    return None
PTR = {}
def build_pointer():
    build_pointer.side = 1
    n = round(TOTAL * FPS); pos = []
    for i in range(n):
        t = i / FPS; name = next(nm for nm, a, b in SC if t < b * B or nm == 'outro')
        REC.clear(); FUNCS[name](WALL.copy(), t - T0[name], t); pos.append((name, REC.get('last')))
    cur = None; prev = None
    for i in range(n):
        t = i / FPS; name, _ = pos[i]; u = t - T0[name]
        if name in ('intro', 'outro', 'demo'): cur = None; prev = name; continue
        if name != prev: build_pointer.side = 1
        tgt = ptr_override(name, u)
        if tgt is None:
            j = min(n - 1, i + LEAD)
            p = pos[j][1] if pos[j][0] == name and pos[j][1] else pos[i][1]
            q = pos[i][1]
            if p and q and abs(p[0] - q[0]) > 6: build_pointer.side = 1 if p[0] > q[0] else -1
            sd = build_pointer.side
            if p is None: tgt = cur
            else: tgt = (clamp(p[0] + sd * 215 - (40 if sd < 0 else 0), 40, W - 90), clamp(p[1] - 190, 330, H - 150))
        if cur is None: cur = tgt if name != 's1' else (405, 742)
        elif tgt is not None:
            a = 0.3 if ptr_override(name, u) is None else 0.45
            cur = (cur[0] + (tgt[0] - cur[0]) * a, cur[1] + (tgt[1] - cur[1]) * a)
        PTR[i] = cur; prev = name

def render(t):
    name = next(n for n, a, b in SC if t < b * B or n == 'outro'); u = t - T0[name]
    im = WALL.copy()
    clock, ccol = FUNCS[name](im, u, t)
    p = PTR.get(round(t * FPS))
    if p: arrow(im, round(p[0]), round(p[1]))
    if name != 'outro':
        if name != 'demo': taskbar(ImageDraw.Draw(im), t, clock, ccol)
        for s in SHAKES:
            a = t - s
            if 0 <= a < 0.22:
                k = 1 - a / 0.22; im2 = Image.new('RGBA', (W, H), BG + (255,)); im2.paste(im, (round(math.sin(a * 80) * 12 * k), round(math.cos(a * 65) * 9 * k))); im = im2
        if 0 <= t - T0['s1'] < 0.1: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - (t - T0['s1']) / 0.1)))))
        d = ImageDraw.Draw(im); d.rectangle((12, 12, 310, 98), fill=BG); im.alpha_composite(LOGO_S, (26, 22))
        st = [s for s in STAMP if s['t'] <= t]
        if st: s = st[-1]; slam(im, s['text'], 50, W / 2, 150, t - s['t'], fill=s['col'], fnt=F_SILKB)
        for c in CAP:
            age = t - c['t']
            if 0 <= age <= c['dur']: slam(im, c['text'], 96, W / 2, 252, age, fill=c['col'], dur=c['dur'])
    else:
        if 0 <= u < 0.22:
            pass
        end = TOTAL - t
        if end < 0.5: im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * clamp(1 - end / 0.5)))))
    return im.convert('RGB')

if __name__ == '__main__':
    import os; os.makedirs(f'{OUT}/chk', exist_ok=True); build_pointer()
    json.dump({'total': TOTAL, 'B': B, 'ev': EV, 'cap': CAP, 'T0': T0}, open(f'{OUT}/meta.json', 'w'))
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for s in sys.argv[2:]:
            render(float(s)).save(f'{OUT}/chk/s_{float(s):05.2f}.jpg', quality=88)
        sys.exit()
    n = round(TOTAL * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '3', '-pix_fmt', 'yuv420p', f'{OUT}/video_noaudio.mp4'], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(render(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done', n, TOTAL)
