# 33M+ GIPHY views GIF "SPINNING AT 33".
# Charcoal room, turntable on a cabinet, two speakers. Cat 24 (right) hops and drops the needle: the record crawls at
# "16", notes come out grey and droopy. Cat 18 (left) hops and kicks the speed switch to "33": the record speeds up,
# speakers pump, notes turn colour. The record pops off the platter, flips to face the camera and becomes a big
# spinning disc with a gold label 33M+ / GIPHY. Milestone-standard title 33M+ + VIEWS ON GIPHY, confetti, cats
# celebrate. Then the disc drops back on the platter, the arm is already back, it spins down: seamless loop.
# Fully code-drawn pixel art (world at 4 px per art pixel); pets = original site atlas cells at 2x nearest.
import math, os, random, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/a/'
W, FPS, N, U = 1024, 15, 144, 4
S = W // U
BG = (12, 13, 15); NAVY = (20, 28, 48); NAVY2 = (28, 38, 64); FLOOR = (18, 22, 34); FLOOR2 = (26, 32, 48)
YEL, GOLD, ORG, RED, WHT, LIME, TEAL, BLUE = (255, 233, 0), (255, 196, 40), (255, 159, 10), (226, 30, 34), (255, 255, 255), (100, 255, 0), (0, 214, 200), (60, 140, 255)
WOOD, WOOD2, WOOD3 = (84, 58, 40), (62, 42, 30), (104, 74, 50)

# ---------------- pixel font ----------------
F = {
'0': ['.####.', '##..##', '##.###', '######', '###.##', '##..##', '.####.'],
'1': ['..##..', '.###..', '..##..', '..##..', '..##..', '..##..', '.####.'],
'3': ['#####.', '....##', '....##', '.####.', '....##', '....##', '#####.'],
'6': ['.####.', '##....', '##....', '#####.', '##..##', '##..##', '.####.'],
'M': ['##...##', '###.###', '#######', '##.#.##', '##...##', '##...##', '##...##'],
'+': ['......', '..##..', '..##..', '######', '..##..', '..##..', '......'],
'V': ['##..##', '##..##', '##..##', '##..##', '##..##', '.####.', '..##..'],
'I': ['####', '.##.', '.##.', '.##.', '.##.', '.##.', '####'],
'E': ['######', '##....', '##....', '#####.', '##....', '##....', '######'],
'W': ['##...##', '##...##', '##...##', '##.#.##', '#######', '###.###', '##...##'],
'S': ['.#####', '##....', '##....', '.####.', '....##', '....##', '#####.'],
'O': ['.####.', '##..##', '##..##', '##..##', '##..##', '##..##', '.####.'],
'N': ['##...##', '###..##', '####.##', '##.####', '##..###', '##...##', '##...##'],
'G': ['.#####', '##....', '##....', '##.###', '##..##', '##..##', '.#####'],
'P': ['#####.', '##..##', '##..##', '#####.', '##....', '##....', '##....'],
'H': ['##..##', '##..##', '##..##', '######', '##..##', '##..##', '##..##'],
'Y': ['##..##', '##..##', '##..##', '.####.', '..##..', '..##..', '..##..'],
'R': ['#####.', '##..##', '##..##', '#####.', '##.##.', '##..##', '##..##'],
}
def grid(text):
    cols = []
    for i, ch in enumerate(text):
        cols.append(np.zeros((7, 3), bool) if ch == ' ' else np.array([[c == '#' for c in r] for r in F[ch]]))
        if i < len(text) - 1: cols.append(np.zeros((7, 1), bool))
    return np.concatenate(cols, 1)
def mask(text, u): return np.repeat(np.repeat(grid(text), u, 0), u, 1)
def glyphs(text, u, col):
    m = mask(text, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)
def dil(m, o): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * o + 1))) > 0

def title(text, u, o=6):
    """milestone standard: yellow top / orange body, thin dark outline + soft shadow, pixel highlight, no box"""
    m = mask(text, u); pad = 34; b = np.zeros((m.shape[0] + 2 * pad, m.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = m
    out = dil(b, o)
    sh = Image.fromarray((out * 190).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))
    im = Image.new('RGBA', out.shape[::-1], (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay.putalpha(sh); im.alpha_composite(lay, (0, 10))
    a = np.asarray(im).copy(); a[out] = (6, 6, 10, 255); yy = np.arange(a.shape[0])[:, None]; sp = pad + 3 * u
    a[b & (yy < sp)] = YEL + (255,); a[b & (yy >= sp)] = ORG + (255,)
    hl = np.zeros_like(b)
    for y in range(pad, pad + m.shape[0], u):
        for x in range(pad, pad + m.shape[1], u):
            if b[y, x] and not b[y - 1, x] and not b[y, x - 1]: hl[y:y + u // 2, x:x + u // 2] = True
    a[hl] = (255, 255, 240, 255); return Image.fromarray(a)
def outlined(layer, o=4):
    """any RGBA layer -> dark outline + soft shadow"""
    al = np.asarray(layer.getchannel('A')) > 0; pad = o + 16
    b = np.zeros((al.shape[0] + 2 * pad, al.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = al; out = dil(b, o)
    sh = Image.fromarray((out * 170).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    im = Image.new('RGBA', out.shape[::-1], (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay.putalpha(sh); im.alpha_composite(lay, (0, 8))
    a = np.asarray(im).copy(); a[out] = (6, 6, 10, 255); im = Image.fromarray(a); im.alpha_composite(layer, (pad, pad)); return im

def giphy_icon(u):
    """GIPHY page icon in pixels: green left, teal/blue bottom, yellow top, red folded corner (no purple)"""
    g = ['YYYYRR.', 'Y...RRR', 'G.....B', 'G.....B', 'G.....B', 'G.....B', 'TTTTTTB']
    cm = {'Y': (255, 243, 92), 'R': (255, 102, 102), 'G': (0, 255, 153), 'B': (60, 140, 255), 'T': (0, 204, 255)}
    im = Image.new('RGBA', (7 * u, 7 * u), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != '.': d.rectangle((x * u, y * u, x * u + u - 1, y * u + u - 1), fill=cm[c] + (255,))
    return im
def caption():
    u = 7; a = glyphs('VIEWS ON', u, WHT); ic = giphy_icon(u); g = glyphs('GIPHY', u, WHT)
    L = Image.new('RGBA', (a.width + 4 * u + ic.width + 2 * u + g.width, a.height), (0, 0, 0, 0))
    L.alpha_composite(a, (0, 0)); L.alpha_composite(ic, (a.width + 4 * u, 0)); L.alpha_composite(g, (a.width + 6 * u + ic.width, 0))
    return outlined(L, 4)

TITLE = title('33M+', 25); CAPI = caption()
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
TX, TY = W // 2, TITLE_Y
STRIP = 34; NSTRIP = math.ceil(TITLE.width / STRIP)
def title_flip(fr, k0, out=False):
    x0 = TX - TITLE.width // 2
    for s in range(NSTRIP):
        k = k0 - int(s * .35)
        st = TITLE.crop((s * STRIP, 0, min(TITLE.width, (s + 1) * STRIP), TITLE.height))
        if k < 0:
            if out: fr.alpha_composite(st, (x0 + s * STRIP, round(TY - st.height / 2)))
            continue
        if out and k >= 2: continue
        if k < 2: st = st.resize((st.width, max(2, round(st.height * ((.65, .25) if out else (.25, .65))[k]))), Image.NEAREST)
        fr.alpha_composite(st, (x0 + s * STRIP, round(TY - st.height / 2)))

def tight(im): return im.crop(im.getchannel('A').getbbox())
_lg = tight(Image.open(A + 'logo.png').convert('RGBA')); _lg = _lg.resize((230, round(_lg.height * 230 / _lg.width)), Image.LANCZOS)
_sh = Image.new('RGBA', _lg.size, (0, 0, 0, 0)); _sh.putalpha(_lg.getchannel('A'))
MARK = Image.new('RGBA', (_lg.width + 8, _lg.height + 8), (0, 0, 0, 0)); MARK.alpha_composite(_sh, (4, 4))
MARK = MARK.filter(ImageFilter.MaxFilter(5)); MARK.alpha_composite(_lg, (2, 2))

# ---------------- pets ----------------
_at = {}
def cell(pid, r, c, s=2):
    k = (pid, r, c, s)
    if k not in _at:
        cl = Image.open(A + f'weird-cats-{pid}-laptop.webp').convert('RGBA').crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))
        a = np.asarray(cl).copy(); al = a[..., 3] > 110; a[..., 3] = np.where(al, 255, 0)
        cc = a[..., :3].astype(int); R, G_, B = cc[..., 0], cc[..., 1], cc[..., 2]
        m = (((B > R + 25) & (R > G_ + 15) & (B > 90)) | ((B > G_ + 40) & (R > G_ + 30) & (B > 120) & (B >= R - 40))) & al
        a[m, :3] = TEAL
        _at[k] = Image.fromarray(a).resize((192 * s, 208 * s), Image.NEAREST)
    return _at[k]
def anim(seq, t, every=3): return seq[(t // every) % len(seq)]
def put_pet(fr, sp, cx, feet): fr.alpha_composite(sp, (round(cx - sp.width / 2), round(feet - sp.height + 24)))

# ---------------- timeline ----------------
HOP_B = (10, 22); ARM_ON = (15, 19)          # cat 24 drops the needle
BANG = (34, 44)                              # cat 18 "!" bubble
HOP_A = (40, 50); SWITCH = 45                # cat 18 kicks the speed switch
ARM_OFF = (62, 66); LIFT0, REVEAL = 64, 76   # record pops up and flips to the camera
TITLE0 = 80; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = 124
DROP0, DROP1 = 124, 136                      # disc goes back to the platter
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def speed(t):                                # degrees per frame
    if t < ARM_ON[1]: return 0
    if t < SWITCH: return 7
    if t < SWITCH + 8: return 7 + (t - SWITCH) * 4
    if t < DROP1: return 41
    return max(0, 41 * (1 - (t - DROP1) / (N - DROP1)))
ANG = np.cumsum([0] + [speed(t) for t in range(N)])

# ---------------- room (art res) ----------------
CAB = (62, 168, 194, 206); DECK = (72, 130, 184, 162); DECK_FRONT = 150
PL = (118, 140, 38, 11)                      # platter / record (cx, cy, rx, ry) in art px
SPK = [(28, 132, 58, 206), (198, 132, 228, 206)]
def room():
    im = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(im)
    for y in range(0, 206, 10):
        off = 0 if (y // 10) % 2 == 0 else 10
        for x in range(-20, S, 20): d.rectangle((x + off, y, x + off + 18, y + 8), fill=(19, 22, 30))
    d.rectangle((0, 206, S, S), fill=FLOOR)
    for y in (214, 226, 242): d.line((0, y, S, y), fill=FLOOR2)
    d.rectangle((0, 204, S, 206), fill=NAVY2)
    # cabinet
    x0, y0, x1, y1 = CAB; d.rectangle((x0 + 3, y0 + 3, x1 + 3, y1 + 1), fill=(8, 9, 12))
    d.rectangle(CAB, fill=WOOD); d.rectangle((x0, y0, x1, y0 + 2), fill=WOOD3); d.rectangle((x0, y1 - 2, x1, y1), fill=WOOD2)
    d.line(((x0 + x1) // 2, y0 + 5, (x0 + x1) // 2, y1 - 4), fill=WOOD2)
    for i in range(6): d.rectangle((x0 + 8 + i * 6, y0 + 8, x0 + 10 + i * 6, y1 - 6), fill=(26, 20, 16))   # records inside
    for i in range(5): d.rectangle((x1 - 40 + i * 6, y0 + 8, x1 - 38 + i * 6, y1 - 6), fill=[(160, 40, 40), (30, 30, 36), (200, 160, 40), (30, 30, 36), (40, 90, 160)][i])
    # deck
    x0, y0, x1, y1 = DECK; d.rectangle((x0 + 2, y0 + 2, x1 + 2, y1 + 1), fill=(8, 9, 12))
    d.rectangle((x0, y0, x1, DECK_FRONT), fill=(58, 62, 74)); d.rectangle((x0, y0, x1, y0 + 1), fill=(84, 90, 104))
    d.rectangle((x0, DECK_FRONT, x1, y1), fill=(36, 40, 50)); d.line((x0, DECK_FRONT, x1, DECK_FRONT), fill=(90, 96, 112))
    cx, cy, rx, ry = PL; d.ellipse((cx - rx - 3, cy - ry - 2, cx + rx + 3, cy + ry + 3), fill=(26, 28, 34))   # platter rim
    d.rectangle((x1 - 14, y0 + 4, x1 - 8, y0 + 8), fill=(120, 126, 140))                                     # pivot base
    d.rectangle((x1 - 8, y0 + 14, x1 - 6, y0 + 17), fill=(90, 96, 112))                                      # arm rest post
    d.rectangle((x1 - 22, DECK_FRONT + 4, x1 - 6, DECK_FRONT + 8), fill=(20, 22, 28))                         # start button
    # speakers (bodies; cones drawn per frame)
    for (a, b, c, e) in SPK:
        d.rectangle((a + 2, b + 2, c + 2, e), fill=(8, 9, 12)); d.rectangle((a, b, c, e), fill=(30, 33, 42)); d.rectangle((a, b, c, b + 1), fill=(48, 52, 64))
    return im.resize((W, W), Image.NEAREST).convert('RGBA')
ROOM = room()

def cone(fr, k):
    d = ImageDraw.Draw(fr)
    for (a, b, c, e) in SPK:
        cx = (a + c) / 2 * U
        for cy, r in ((b + 16, 9), (b + 46, 12)):
            rr = (r + k) * U; d.ellipse((cx - rr, cy * U - rr, cx + rr, cy * U + rr), fill=(16, 18, 24))
            rr = (r - 3 + k) * U; d.ellipse((cx - rr, cy * U - rr, cx + rr, cy * U + rr), fill=(44, 48, 60))
            rr = 3 * U; d.ellipse((cx - rr, cy * U - rr, cx + rr, cy * U + rr), fill=(80, 86, 100))

# ---------------- the record ----------------
def disc(cx, cy, rx, ry, ang, gold):
    """record at art resolution, upscaled 4x nearest. grooves + rotating light wedges + label."""
    x0, y0 = int(cx - rx - 2), int(cy - ry - 2); w, h = int(2 * rx + 5), int(2 * ry + 5)
    yy, xx = np.mgrid[0:h, 0:w]; nx = (xx + x0 + .5 - cx) / rx; ny = (yy + y0 + .5 - cy) / ry
    r = np.sqrt(nx * nx + ny * ny); th = np.degrees(np.arctan2(ny, nx))
    a = np.zeros((h, w, 4), np.uint8)
    rec = r <= 1; a[rec] = (14, 14, 18, 255)
    ring = ((r * 14).astype(int) % 2 == 0) & rec & (r > .42); a[ring] = (26, 26, 32, 255)
    lit = rec & (r > .42) & (r < .97) & (np.cos(np.radians(2 * (th - ang))) > .86); a[lit] = (78, 82, 96, 255)
    lit2 = rec & (r > .42) & (r < .97) & (np.cos(np.radians(2 * (th - ang))) > .97); a[lit2] = (130, 136, 150, 255)
    a[rec & (r > .95)] = (40, 40, 48, 255)
    lab = r <= .38; a[lab] = (GOLD if gold else RED) + (255,)
    a[lab & (r > .33)] = ((200, 140, 20) if gold else (160, 20, 24)) + (255,)
    if not gold:                                                        # a white tick on the label shows the spin
        a[lab & (r > .14) & (r < .3) & (np.cos(np.radians(th - ang)) > .9)] = (255, 236, 220, 255)
    a[r <= .07] = (10, 10, 12, 255)
    im = Image.fromarray(a).resize((w * U, h * U), Image.NEAREST)
    return im, (x0 * U, y0 * U)
LAB_TOP = glyphs('33M+', 4, (40, 22, 6)); LAB_BOT = glyphs('GIPHY', 3, (40, 22, 6))

def disc_state(t):
    cx, cy, rx, ry = PL; big = (128, 138, 50, 50)
    if LIFT0 <= t < DROP1:
        if t < REVEAL: k = ease_io((t - LIFT0) / (REVEAL - LIFT0))
        elif t < DROP0: k = 1
        else: k = 1 - ease_io((t - DROP0) / (DROP1 - DROP0))
        hop = math.sin(k * math.pi) * 14 if (t < REVEAL or t >= DROP0) else 0
        return tuple(p + (q - p) * k for p, q in zip((cx, cy, rx, ry), big)), hop, k
    return (cx, cy, rx, ry), 0, 0

# ---------------- tonearm ----------------
PIV = ((DECK[2] - 11) * U, (DECK[1] + 6) * U)
REST = (math.radians(92), 50); PLAY = (math.radians(166), 118)
def arm_k(t):
    if t < ARM_ON[0]: return 0
    if t < ARM_ON[1]: return ease((t - ARM_ON[0]) / (ARM_ON[1] - ARM_ON[0]))
    if t < ARM_OFF[0]: return 1
    if t < ARM_OFF[1]: return 1 - ease((t - ARM_OFF[0]) / (ARM_OFF[1] - ARM_OFF[0]))
    return 0
def arm(fr, k):
    an = REST[0] + (PLAY[0] - REST[0]) * k; ln = REST[1] + (PLAY[1] - REST[1]) * k
    hx, hy = PIV[0] + math.cos(an) * ln, PIV[1] + math.sin(an) * ln * .55 + 6
    d = ImageDraw.Draw(fr)
    d.line((PIV[0] + 4, PIV[1] + 6, hx + 4, hy + 6), fill=(8, 9, 12), width=8)
    d.line((PIV[0], PIV[1], hx, hy), fill=(196, 202, 214), width=8); d.line((PIV[0], PIV[1] - 2, hx, hy - 2), fill=(240, 242, 248), width=2)
    d.rectangle((hx - 10, hy - 6, hx + 10, hy + 8), fill=(60, 64, 76)); d.rectangle((hx - 10, hy - 6, hx + 10, hy - 4), fill=(140, 146, 160))
    d.rectangle((PIV[0] - 10, PIV[1] - 10, PIV[0] + 10, PIV[1] + 8), fill=(150, 156, 170)); d.rectangle((PIV[0] - 6, PIV[1] - 6, PIV[0] + 6, PIV[1] + 4), fill=(60, 64, 76))
    d.rectangle((PIV[0] + 10, PIV[1] - 6, PIV[0] + 26, PIV[1] + 6), fill=(70, 74, 88))   # counterweight
    return hx, hy

def lcd(fr, t):
    x0, y0 = (DECK[0] + 6) * U, (DECK_FRONT + 2) * U; d = ImageDraw.Draw(fr)
    d.rectangle((x0, y0, x0 + 64, y0 + 36), fill=(6, 8, 10)); d.rectangle((x0, y0, x0 + 64, y0 + 2), fill=(60, 64, 76))
    on = t >= SWITCH and not (t >= DROP1 + 4)
    if (t < ARM_ON[1] or t >= DROP1 + 4) and not on: g = glyphs('16', 3, (70, 74, 86))
    elif on: g = glyphs('33', 3, YEL if (t - SWITCH) % 4 < 2 or t > SWITCH + 10 else WHT)
    else: g = glyphs('16', 3, (238, 80, 60))
    fr.alpha_composite(g, (x0 + 32 - g.width // 2, y0 + 8))
    if SWITCH <= t < SWITCH + 5:
        for i in range(6):
            a = i * math.pi / 3 + t; d.line((x0 + 32 + math.cos(a) * 44, y0 + 18 + math.sin(a) * 30, x0 + 32 + math.cos(a) * 60, y0 + 18 + math.sin(a) * 42), fill=YEL, width=5)

# ---------------- notes, confetti, sparkles ----------------
NOTE = ['...##.', '...#.#', '...#..', '...#..', '.###..', '####..', '.##...']
def note_img(col, u=5):
    im = Image.new('RGBA', (6 * u + 6, 7 * u + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y, r in enumerate(NOTE):
        for x, c in enumerate(r):
            if c == '#': d.rectangle((x * u, y * u, x * u + u + 5, y * u + u + 5), fill=(6, 6, 10, 255))
    for y, r in enumerate(NOTE):
        for x, c in enumerate(r):
            if c == '#': d.rectangle((x * u + 3, y * u + 3, x * u + u + 2, y * u + u + 2), fill=col + (255,))
    return im
NOTE_COL = [YEL, TEAL, RED, LIME, ORG, BLUE, WHT]
NOTES_GREY = note_img((110, 114, 130)); NOTES_C = [note_img(c) for c in NOTE_COL]
def notes(fr, t):
    for j in range(40):
        b = ARM_ON[1] + 2 + j * 3
        if b > DROP1 + 2: break
        age = t - b; slow = b < SWITCH
        life = 22 if slow else 18
        if not (0 <= age < life): continue
        rnd = random.Random(j * 31)
        if t >= LIFT0 and not (REVEAL <= t < DROP0): continue
        if REVEAL <= b < DROP0:                                         # notes burst out of the big disc
            ang = rnd.uniform(0, 2 * math.pi); x = 512 + math.cos(ang) * (200 + age * 16); y = 552 + math.sin(ang) * (200 + age * 12) - age * 4
            im = NOTES_C[j % len(NOTES_C)]
        elif slow:                                                      # droopy: crawl up, sag, tilt
            x = (PL[0] - 10 + rnd.uniform(-16, 26)) * U + age * 2; y = (PL[1] - 10) * U - age * 7 + age * age * .32
            im = NOTES_GREY.rotate(-age * 3, resample=Image.NEAREST, expand=True)
        else:
            x = (PL[0] + rnd.uniform(-26, 26)) * U + 18 * math.sin(age / 2 + j); y = (PL[1] - 8) * U - age * 22
            im = NOTES_C[j % len(NOTES_C)]
        fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

CONF = [(random.Random(i).uniform(40, 984), random.Random(i + 99).uniform(-500, -20), random.Random(i + 7).choice([YEL, TEAL, RED, ORG, LIME, WHT, BLUE, GOLD]),
         random.Random(i + 3).uniform(5, 11), random.Random(i + 5).uniform(-2, 2), random.Random(i + 11).choice([(8, 8), (12, 6), (6, 12)])) for i in range(90)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
rs = random.Random(3333)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(16)]
def glow(r, a):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 512, 552
    for k in range(10, 0, -1):
        rr = r * k / 10; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=GOLD + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(18))

# ---------------- cats ----------------
IDLE = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
WIN = [(8, c) for c in range(6)]
def hop(t, a, b, hgt):
    return math.sin((t - a) / (b - a) * math.pi) * hgt if a <= t < b else 0
def groove(t, ph=0):
    """(bob up px, sway x px, squash) to the music: breathe, slow sag at 16, hard bounce at 33, party jumps"""
    if t < ARM_ON[1] or t >= DROP1 + 2:
        return 3 * (1 + math.sin((t + ph) / 4)), 0, 0
    if t < SWITCH:                                       # 16 rpm: heavy, sleepy sway
        p = (t + ph) / 12 * 2 * math.pi
        return 6 + 6 * math.sin(p), 12 * math.sin(p / 2), .05 * max(0, -math.sin(p))
    if t < LIFT0:                                        # 33 rpm: bounce on every beat
        q = ((t + ph) % 4) / 4
        return 26 * math.sin(q * math.pi), 16 * math.sin((t + ph) / 8 * 2 * math.pi), (.1 if q < .25 else 0)
    if t < REVEAL:                                       # watch the record fly: stretch up
        return 8 + (t - LIFT0) * 1.5, 0, -.06
    if t < DROP0:                                        # party: big alternating jumps with squash on landing
        q = ((t - REVEAL + ph) % 8) / 8
        return 64 * math.sin(q * math.pi), 22 * math.sin((t + ph) / 16 * 2 * math.pi), (.12 if q < .14 else (-.08 if q < .5 else 0))
    q = ((t + ph) % 6) / 6                               # settling down
    return 12 * math.sin(q * math.pi), 0, 0
def squash(sp, k):
    if abs(k) < .01: return sp
    return sp.resize((round(sp.width * (1 + k)), round(sp.height * (1 - k))), Image.NEAREST)
def cat24(t):                                # right: drops the needle
    up, sx, sq = groove(t, 2)
    h = hop(t, *HOP_B, 140); dx = -70 * math.sin((t - HOP_B[0]) / (HOP_B[1] - HOP_B[0]) * math.pi) if HOP_B[0] <= t < HOP_B[1] else 0
    if HOP_B[0] <= t < HOP_B[1]: up, sx, sq = 0, 0, (-.12 if t - HOP_B[0] < 5 else .12 if HOP_B[1] - t < 2 else 0)
    if REVEAL <= t < DROP0: rc = anim(WIN, t, 2)
    elif LIFT0 <= t < REVEAL: rc = anim([(5, c) for c in range(8)], t, 2)
    elif SWITCH <= t < LIFT0: rc = anim([(4, 0), (4, 1), (4, 2), (4, 3), (4, 4)], t, 2)
    elif ARM_ON[1] <= t < SWITCH: rc = anim([(6, c) for c in range(6)], t, 3)
    else: rc = anim(IDLE, t, 3)
    return squash(cell('24', *rc), sq), 858 + dx + sx, 1000 - h - up
def cat18(t):                                # left: kicks the switch
    up, sx, sq = groove(t, 0)
    h = hop(t, *HOP_A, 130); dx = 80 * math.sin((t - HOP_A[0]) / (HOP_A[1] - HOP_A[0]) * math.pi) if HOP_A[0] <= t < HOP_A[1] else 0
    if HOP_A[0] <= t < HOP_A[1]: up, sx, sq = 0, 0, (-.12 if t - HOP_A[0] < 5 else .12 if HOP_A[1] - t < 2 else 0)
    if BANG[0] <= t < BANG[1]: rc = anim([(5, c) for c in range(8)], t, 2); up += 10 * abs(math.sin(t))
    elif REVEAL <= t < DROP0: rc = anim(WIN, t, 2)
    elif LIFT0 <= t < REVEAL: rc = anim([(5, c) for c in range(8)], t, 2)
    elif SWITCH <= t < LIFT0: rc = anim([(4, 0), (4, 1), (4, 2), (4, 3), (4, 4)], t, 2)
    elif ARM_ON[1] <= t < BANG[0]: rc = anim([(6, c) for c in range(6)], t, 3)
    else: rc = anim(IDLE, t, 3)
    return squash(cell('18', *rc), sq), 168 + dx + sx, 1000 - h - up

def render(t):
    fr = ROOM.copy()
    if REVEAL - 6 <= t < DROP0 + 8:
        k = min(1, (t - REVEAL + 6) / 6) * (1 if t < DROP0 else max(0, 1 - (t - DROP0) / 8))
        fr.alpha_composite(glow(330 + 22 * math.sin(t / 3), k))
    pump = 0
    if ARM_ON[1] <= t < DROP1:
        pump = (1 if (t // (6 if t < SWITCH else 2)) % 2 else 0) * (1 if t < SWITCH else 2)
    cone(fr, pump)
    lcd(fr, t)
    (cx, cy, rx, ry), hp, k = disc_state(t)
    ang = ANG[t]; gold = t >= REVEAL - 2 and t < DROP0 + 4
    big = k > .02
    if not big:
        im, xy = disc(cx, cy, rx, ry, ang, False); fr.alpha_composite(im, xy)
        arm(fr, arm_k(t))
    else:
        d = ImageDraw.Draw(fr); px, py, prx, pry = PL                    # empty platter mat
        d.ellipse(((px - prx) * U, (py - pry) * U, (px + prx) * U, (py + pry) * U), fill=(44, 46, 54))
        d.ellipse(((px - 2) * U, (py - 1) * U, (px + 2) * U, (py + 1) * U), fill=(150, 156, 170))
        arm(fr, arm_k(t))
        im, xy = disc(cx, cy - hp, rx, ry, ang, gold); fr.alpha_composite(im, xy)
        if gold and ry / rx > .9:
            r = rx * U; ct = ((cx) * U, (cy - hp) * U)
            fr.alpha_composite(LAB_TOP, (int(ct[0] - LAB_TOP.width / 2), int(ct[1] - r * .2 - LAB_TOP.height / 2)))
            fr.alpha_composite(LAB_BOT, (int(ct[0] - LAB_BOT.width / 2), int(ct[1] + r * .19 - LAB_BOT.height / 2)))
    notes(fr, t)
    if REVEAL <= t < DROP0:
        for i in range(6):
            ph = (t - REVEAL + i * 3) % 10; a = i * math.pi / 3 + .4
            if ph < 6: spark(fr, int(512 + math.cos(a) * 236), int(552 + math.sin(a) * 236), [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
    for f in (cat18, cat24):
        sp, x, feet = f(t); put_pet(fr, sp, x, feet)
    if REVEAL <= t < DROP0 + 6: confetti(fr, t - REVEAL)
    if TITLE0 <= t < TITLE_OUT: title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - SWITCH < 4: sh = ((0, 7), (4, -3), (-2, 1), (1, 0))[t - SWITCH]
    if 0 <= t - REVEAL < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - REVEAL]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {REVEAL: .55, REVEAL + 1: .25, REVEAL + 2: .08, TITLE_DONE: .4, TITLE_DONE + 1: .18, TITLE_DONE + 2: .06, SWITCH: .12}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

def depurple(im):
    hsv = np.asarray(im.convert('HSV')).copy(); h = hsv[..., 0].astype(int) * 360 / 255
    m = (h > 250) & (h < 335) & (hsv[..., 1] > 60) & (hsv[..., 2] > 50)
    if m.any():
        hsv[..., 0] = np.where(m & (h < 292), int(222 * 255 / 360), np.where(m, int(352 * 255 / 360), hsv[..., 0]))
        im = Image.fromarray(hsv, 'HSV').convert('RGB')
    return im

def encode(src, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], check=True)

def contact(fs, path, get=render):
    th = [get(f).resize((384, 384), Image.LANCZOS) for f in fs]
    cs = Image.new('RGB', (384 * 4, 384 * ((len(th) + 3) // 4)), (0, 0, 0))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 384, (i // 4) * 384))
    cs.save(path)

if __name__ == '__main__':
    os.makedirs(HERE + '/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact([int(x) for x in sys.argv[2].split(',')], HERE + '/out/contact.png'); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'frame':
        render(int(sys.argv[2])).save(HERE + '/out/frame.png'); sys.exit()
    out = HERE + '/frames'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, HERE + '/out/weirdcats-33m-vinyl-1024.gif', 1024, 128)
    encode(out, HERE + '/out/weirdcats-33m-vinyl-x.gif', 720, 96)
    contact([0, 12, 17, 28, 38, 45, 52, 68, 74, 78, 92, 110, 126, 132, 138, 143], HERE + '/out/weirdcats-33m-vinyl-contact.png', lambda f: Image.open(f'{out}/{f:03d}.png'))
    for f in sorted(os.listdir(HERE + '/out')):
        if f.endswith('.gif'): print(f, round(os.path.getsize(HERE + '/out/' + f) / 1e6, 2), 'MB')
