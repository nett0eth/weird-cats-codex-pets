# "MONDAY" schedule GIF (07/12/2026). Cozy morning room, a split-flap board titled MONDAY flips in four lines,
# one after another, each with a small clack shake:
#   HALF PRICE MINT - LIVE (0.006 struck -> 0.003 ETH) / THE REVEAL - TODAY / WEIRD LEGENDS - NEW COLLECTION /
#   AIRDROP - SOON (MINTED OR SWEPT EARLY). Final beat: board glows, confetti, BUSY MONDAY tag; rows flip back to blank
# for a seamless loop. Pets: 05 (half asleep with coffee, wakes up), 18 (looks at the board, reacts), 21 (celebrates).
# Art = GPT (gen/room.png, gen/props.png). Code only crops / scales / pastes / times; pets = site atlas cells, 2x nearest.
# Same title code, logo placement and depurple() filter as the 32M GIF (weirdcats-32m-giphy/compose32.py).
import math, os, random, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); A = HERE + '/a/'; G = HERE + '/gen/'
sys.path.insert(0, 'D:/Claude Code/weirdcats-21m-giphy')
import compose21v2 as P
CAP = P.CAP
CAP.G['0'] = ['.####.', '##..##', '##..##', '##..##', '##..##', '##..##', '.####.']
CAP.G['-'] = ['.....', '.....', '.....', '#####', '#####', '.....', '.....']
W, FPS, N = 1024, 15, 144
YEL, GOLD, ORG, RED, WHT, TEAL, LIME = (255, 233, 0), (255, 196, 40), (255, 159, 10), (226, 30, 34), (255, 255, 255), (0, 214, 200), (170, 255, 40)
CREAM = (240, 236, 222)

def fit(im, f): return im.resize((max(3, round(im.width * f)), max(3, round(im.height * f))), Image.NEAREST)
def tight(im): return im.crop(im.getchannel('A').getbbox())
def paste(fr, im, cx, cy): fr.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
def printed(text, u, col):
    m = P.grid_mask(text, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)
def q(im, k):
    a = im.getchannel('A'); o = im.convert('RGB').quantize(k, method=Image.MAXCOVERAGE, kmeans=4, dither=Image.NONE).convert('RGBA'); o.putalpha(a); return o

# ---------------- milestone-standard title (same as 27M-32M): yellow/orange split, thin dark outline, soft shadow ----------------
def title(text, u, o=6):
    m = P.grid_mask(text, u); pad = 34; b = np.zeros((m.shape[0] + 2 * pad, m.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = m
    out = ndi.binary_dilation(b, np.ones((2 * o + 1, 2 * o + 1), bool))
    sh = Image.fromarray((out * 190).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(3, o + 1)))
    im = Image.new('RGBA', out.shape[::-1], (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay.putalpha(sh); im.alpha_composite(lay, (0, max(4, o + 2)))
    a = np.asarray(im).copy(); a[out] = (6, 6, 10, 255); yy = np.arange(a.shape[0])[:, None]; sp = pad + 3 * u
    a[b & (yy < sp)] = (255, 233, 0, 255); a[b & (yy >= sp)] = (255, 159, 10, 255)
    hl = np.zeros_like(b)
    for y in range(pad, pad + m.shape[0], u):
        for x in range(pad, pad + m.shape[1], u):
            if b[y, x] and not b[y - 1, x] and not b[y, x - 1]: hl[y:y + max(1, u // 2), x:x + max(1, u // 2)] = True
    a[hl] = (255, 255, 240, 255); return Image.fromarray(a)

_lg = tight(Image.open(A + 'weird-cats-logo-2026.png').convert('RGBA')); _lg = _lg.resize((230, round(_lg.height * 230 / _lg.width)), Image.LANCZOS)
_sh = Image.new('RGBA', _lg.size, (0, 0, 0, 0)); _sh.putalpha(_lg.getchannel('A'))
MARK = Image.new('RGBA', (_lg.width + 8, _lg.height + 8), (0, 0, 0, 0)); MARK.alpha_composite(_sh, (4, 4))
MARK = MARK.filter(ImageFilter.MaxFilter(5)); MARK.alpha_composite(_lg, (2, 2))

# ---------------- pets: site atlas cells, hard alpha, 2x nearest; violet bubble outline -> teal ----------------
_at = {}
def cell(pid, r, c, s=2):
    k = (pid, r, c, s)
    if k not in _at:
        cl = Image.open(A + f'weird-cats-{pid}-laptop.webp').convert('RGBA').crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))
        a = np.asarray(cl).copy(); al = a[..., 3] > 110; a[..., 3] = np.where(al, 255, 0)
        cc = a[..., :3].astype(int); R, G_, B = cc[..., 0], cc[..., 1], cc[..., 2]
        m = (((B > R + 25) & (R > G_ + 15) & (B > 90)) | ((B > G_ + 40) & (R > G_ + 30) & (B > 120) & (B >= R - 40))) & al
        a[m, :3] = TEAL
        _at[k] = Image.fromarray(a).resize((192 * s, 208 * s), Image.NEAREST) if s != 1 else Image.fromarray(a)
    return _at[k]
def anim(seq, t, every=3): return seq[(t // every) % len(seq)]
def put_pet(fr, sp, cx, feet): fr.alpha_composite(sp, (round(cx - sp.width / 2), round(feet - 190 * 2)))

# ---------------- GPT room ----------------
RAW = q(Image.open(G + 'room.png').convert('RGBA'), 40)
S = W / RAW.width
def a2f(v): return round(v * S)
ROOM = RAW.resize((W, W), Image.NEAREST)
PANEL = (a2f(103), a2f(314), a2f(1151), a2f(731))          # empty dark panel of the board (final px)
FRAME = (a2f(68), a2f(186), a2f(1188), a2f(766))           # outer black frame
HEAD_Y = (a2f(222) + a2f(312)) // 2                          # header strip centre
BX = (PANEL[0] + PANEL[2]) // 2

# ---------------- GPT props (green chroma sheet) ----------------
pr = np.asarray(Image.open(G + 'props.png').convert('RGBA')).copy(); pc = pr[..., :3].astype(int)
key = (pc[..., 1] > 150) & (pc[..., 0] < 120) & (pc[..., 2] < 120) & (pc[..., 1] > pc[..., 0] + 80)
pr[key, 3] = 0; PROPS = Image.fromarray(pr)
def part(box):
    sub = np.asarray(PROPS.crop(box)).copy(); al = sub[..., 3] > 0
    lab, n = ndi.label(al); sizes = ndi.sum(al, lab, range(1, n + 1)); keep = ndi.binary_fill_holes(lab == (np.argmax(sizes) + 1))
    sub[..., 3] = np.where(keep & al | keep & ndi.binary_fill_holes(keep), sub[..., 3], 0); sub[~keep, 3] = 0
    return tight(Image.fromarray(sub))
TW, TH, PITCH = 26, 36, 27
TILE = part((60, 50, 370, 460)).resize((TW, TH), Image.BOX)
_ta = np.asarray(TILE).copy(); _ta[..., 3] = np.where(_ta[..., 3] > 100, 255, 0); TILE = Image.fromarray(_ta)
MUG = part((500, 80, 920, 470)); MUG = MUG.resize((68, round(MUG.height * 68 / MUG.width)), Image.BOX)
_ma = np.asarray(MUG).copy(); _ma[..., 3] = np.where(_ma[..., 3] > 100, 255, 0); MUG = Image.fromarray(_ma)
STEAM = []
_lab, _n = ndi.label(pr[120:400, 1000:1480, 3] > 0)
for sl in ndi.find_objects(_lab):
    x0, x1, y0, y1 = sl[1].start + 1000, sl[1].stop + 1000, sl[0].start + 120, sl[0].stop + 120
    if (x1 - x0) * (y1 - y0) > 400: STEAM.append(PROPS.crop((x0, y0, x1, y1)))
STEAM = [fit(s, 30 / s.height) for s in STEAM]
PIECES, SPARK = [], []
_lab, _n = ndi.label(pr[520:, :, 3] > 0)
for sl in ndi.find_objects(_lab):
    x0, x1, y0, y1 = sl[1].start, sl[1].stop, sl[0].start + 520, sl[0].stop + 520
    if (x1 - x0) * (y1 - y0) < 150: continue
    p_ = PROPS.crop((x0, y0, x1, y1)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    is_spark = any(abs(cx - sx) < 50 and abs(cy - sy) < 50 for sx, sy in ((397, 683), (1112, 675), (680, 900), (1153, 905)))
    (SPARK if is_spark else PIECES).append(p_)
SPARK.sort(key=lambda s: -s.width * s.height)
PIECES = [fit(p, 24 / max(p.size)) for p in PIECES]
SPARK = [fit(s, 46 / max(s.size)) for s in SPARK]

# ---------------- the board: 28 split-flap tiles per row, 4 rows ----------------
COLS = 28; X0 = BX - (COLS * PITCH) // 2 + 1
ROW_Y = [PANEL[1] + 18 + i * 80 for i in range(4)]
ROWS = [('HALF PRICE MINT', 'LIVE', LIME), ('THE REVEAL', 'TODAY', YEL), ('WEIRD LEGENDS', 'NEW COLLECTION', TEAL), ('AIRDROP', 'SOON', ORG)]
def row_cells(i):
    name, st, col = ROWS[i]; cells = [(' ', CREAM)] * COLS
    for k, ch in enumerate(name): cells[k] = (ch, CREAM)
    for k, ch in enumerate(st): cells[COLS - len(st) + k] = (ch, col)
    return cells
TARGET = [row_cells(i) for i in range(4)]
_gl = {}
def glyph(ch, col, squash=1.0):
    k = (ch, col, squash)
    if k not in _gl:
        im = printed(ch, 3, col)
        if squash != 1.0: im = im.resize((im.width, max(2, round(im.height * squash))), Image.NEAREST)
        _gl[k] = im
    return _gl[k]
RAND = [c for c in 'ABCDEFGHIKLMNOPRSTUVWXY0123456789']
L = [10, 34, 58, 82]                       # line flip starts
SETTLE = [[L[r] + 3 + round(c * .33) + random.Random(r * 100 + c).randint(0, 2) for c in range(COLS)] for r in range(4)]
DONE = [max(s) + 1 for s in SETTLE]
GLOW0 = 104; RESET = 126
RSETTLE = [[RESET + 2 + round(c * .25) + random.Random(900 + r * 50 + c).randint(0, 2) + r for c in range(COLS)] for r in range(4)]

def tile_state(r, c, t):
    """returns (char, colour, squash)"""
    tgt = TARGET[r][c]
    if t < L[r]: return ' ', CREAM, 1
    if t >= RESET:                                        # flip back to blank
        st = RSETTLE[r][c]
        if tgt[0] == ' ' or t >= st: return ' ', CREAM, 1
        if t == st - 1: return tgt[0], tgt[1], .45
        return random.Random(t * 977 + r * 31 + c).choice(RAND), CREAM, 1
    st = SETTLE[r][c]
    if t >= st: return tgt[0], tgt[1], 1
    if tgt[0] == ' ' and c not in (13, 14, 15): return ' ', CREAM, 1   # blank tiles mostly stay put (less noise)
    if t == st - 1: return (tgt[0] if tgt[0] != ' ' else 'A'), tgt[1], .45
    return random.Random(t * 131 + r * 17 + c).choice(RAND), CREAM, 1

def clack(r, t):
    k = t - DONE[r]
    return (0, 3, -2, 1)[k] if 0 <= k < 4 else 0

def draw_board(fr, t):
    for r in range(4):
        dy = clack(r, t); y = ROW_Y[r] + dy
        for c in range(COLS):
            x = X0 + c * PITCH; fr.alpha_composite(TILE, (x, y))
            ch, col, sq = tile_state(r, c, t)
            if ch != ' ':
                g = glyph(ch, col, sq); gx = x + (TW - g.width) // 2
                gy = y + (TH - g.height) // 2 if sq == 1 else y + TH // 2 - g.height
                fr.alpha_composite(g, (gx, gy))

# sub-lines
SUB_U = 3
OLD = printed('0.006', SUB_U, (150, 156, 160)); NEW = printed('0.003 ETH', SUB_U, YEL)
SUB4 = printed('MINTED OR SWEPT EARLY', 2, (150, 205, 200))
S1_Y = ROW_Y[0] + TH + 7; S4_Y = ROW_Y[3] + TH + 8
P0 = DONE[0] + 1                            # price: old shows, strike wipes, new pops
def draw_subs(fr, t):
    if t >= RESET: return
    if t >= P0:
        fr.alpha_composite(OLD, (X0, S1_Y))
        k = t - (P0 + 3)
        if k >= 0:
            w = round(OLD.width * min(1, (k + 1) / 4)) + 6
            ImageDraw.Draw(fr).rectangle((X0 - 3, S1_Y + OLD.height // 2 - 2, X0 - 3 + w, S1_Y + OLD.height // 2 + 1), fill=RED + (255,))
        k2 = t - (P0 + 8)
        if k2 >= 0:
            im = NEW if k2 > 1 else fit(NEW, (.6, .85)[k2])
            fr.alpha_composite(im, (X0 + OLD.width + 22, S1_Y + (NEW.height - im.height) // 2))
            if k2 < 5: paste(fr, fit(SPARK[1 % len(SPARK)], [.5, .8, 1, .7, .4][k2]), X0 + OLD.width + 22 + NEW.width + 14, S1_Y + 4)
    if t >= DONE[3] + 2:
        n = min(len('MINTED OR SWEPT EARLY'), (t - DONE[3] - 2) * 3)
        if n: fr.alpha_composite(SUB4.crop((0, 0, min(SUB4.width, n * 14), SUB4.height)), (X0, S4_Y))

HEAD = title('MONDAY', 7, 3); HEAD = HEAD.crop(HEAD.getbbox())
BUSY = title('BUSY MONDAY', 5, 3); BUSY = BUSY.crop(BUSY.getbbox())
BUSY_Y = (FRAME[1]) // 2 + 34
def tag_in(fr, k):
    if k < 0: return
    sc = (.3, .7, 1.12, 1.0)[min(3, k)]; im = BUSY if sc == 1 else BUSY.resize((max(2, round(BUSY.width * sc)), max(2, round(BUSY.height * sc))), Image.NEAREST)
    paste(fr, im, BX, BUSY_Y)

# board glow (gold halo around the frame)
def _halo():
    m = np.zeros((W, W), np.uint8); x0, y0, x1, y1 = FRAME; m[y0 - 10:y1 + 10, x0 - 10:x1 + 10] = 255
    im = Image.fromarray(m).filter(ImageFilter.GaussianBlur(26)); a = np.asarray(im).astype(float)
    inner = np.zeros_like(a); inner[y0 + 8:y1 - 8, x0 + 8:x1 - 8] = 1; a = a * (1 - inner)
    return a / a.max()
HALO = _halo()
def glow(fr, k):
    if k <= 0: return
    lay = np.zeros((W, W, 4), np.uint8); lay[..., :3] = GOLD; lay[..., 3] = (HALO * 200 * k).astype(np.uint8)
    fr.alpha_composite(Image.fromarray(lay))
    pnl = Image.new('RGBA', (PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]), GOLD + (int(26 * k),)); fr.alpha_composite(pnl, PANEL[:2])

# ---------------- pets ----------------
A_X, B_X, C_X, FEET = 190, 830, 505, 988      # A = 05 (coffee), B = 18 (reacts, right), C = 21 (celebrates, centre)
WAKE = DONE[0]
SLEEPY = [(0, 4), (0, 5), (0, 6), (0, 5)]
IDLE = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
def hop(t, t0, t1, h=24, per=5):
    return abs(math.sin((t - t0) / per * math.pi)) * h if t0 <= t < t1 else 0
def petA(t):
    if t < WAKE or t >= RESET + 4: rc = anim(SLEEPY, t, 6); lift = 4 if (t // 6) % 4 == 3 else 0   # slow drowsy nod
    elif t < WAKE + 8: rc = (5, 0); lift = 0
    elif t < GLOW0: rc = anim([(0, 0), (0, 2), (0, 0), (0, 4)], t, 4); lift = 0
    else: rc = anim([(8, 2), (8, 0), (8, 4), (8, 5)], t, 3); lift = 0
    jump = [16, 10, 4][t - WAKE] if 0 <= t - WAKE < 3 else 0
    return cell('05', *rc), A_X, FEET + lift - jump - hop(t, GLOW0 + 2, RESET - 2, 20)
def mug_pos(t, feet):
    x, y = A_X + 44, feet - 92
    for s0 in (2, 50, 74, 136):                       # sips
        k = t - s0
        if 0 <= k < 8: y -= (0, 20, 36, 40, 40, 36, 20, 0)[k]; x -= (0, 4, 8, 10, 10, 8, 4, 0)[k]
    if 0 <= t - WAKE < 4: y -= (30, 18, 8, 2)[t - WAKE]
    return x, y
def petB(t):
    rs = [i for i in range(4) if 0 <= t - DONE[i] < 7]
    if t >= GLOW0 and t < RESET: rc = anim([(8, 0), (8, 2), (8, 5), (8, 1)], t, 3)
    elif rs: rc = (5, 0)
    elif any(L[i] <= t < DONE[i] for i in range(4)): rc = anim([(2, 0), (2, 3), (2, 4)], t, 3)   # looks at the flapping row
    else: rc = anim(IDLE, t + 7, 3)
    h = sum(hop(t, DONE[i], DONE[i] + 5, 18) for i in range(4)) + hop(t, GLOW0 + 4, RESET - 2, 24)
    return cell('18', *rc), B_X, FEET - h
def petC(t):
    if GLOW0 <= t < RESET: rc = anim([(5, 3), (5, 4), (8, 1), (5, 6)], t, 3); h = hop(t, GLOW0, RESET - 2, 34, 4)
    elif 0 <= t - DONE[3] < 6: rc = (5, 0); h = 0
    else: rc = anim(IDLE, t + 3, 3); h = 0
    return cell('21', *rc), C_X, FEET - h

CONF = [(random.Random(i).uniform(40, 984), random.Random(i + 99).uniform(-520, -20), random.Random(i + 7).randrange(len(PIECES)),
         random.Random(i + 3).uniform(6, 12), random.Random(i + 5).uniform(-2, 2)) for i in range(70)]
_rot = {}
def piece(i, k):
    if (i, k) not in _rot: _rot[(i, k)] = PIECES[i].transpose([Image.FLIP_LEFT_RIGHT, Image.ROTATE_90, Image.FLIP_TOP_BOTTOM, Image.ROTATE_270][k]) if k < 4 else PIECES[i]
    return _rot[(i, k)]
def confetti(fr, age):
    for j, (x, y, i, vy, vx) in enumerate(CONF):
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -30 < yy < W: fr.alpha_composite(piece(i, ((age + j) // 2) % 5), (int(xx), int(yy)))
SPK_C = [(FRAME[0] + 6, FRAME[1] + 6), (FRAME[2] - 6, FRAME[1] + 6), (FRAME[0] + 6, FRAME[3] - 6), (FRAME[2] - 6, FRAME[3] - 6), (BX, FRAME[1] - 4)]
def sparkles(fr, t):
    age = t - GLOW0
    for i, (x, y) in enumerate(SPK_C):
        ph = (age + i * 3) % 10
        if ph < 6: paste(fr, fit(SPARK[i % len(SPARK)], [.4, .6, .8, .8, .6, .4][ph]), x, y)
def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def render(t):
    fr = ROOM.copy()
    paste(fr, HEAD, BX, HEAD_Y)
    draw_board(fr, t); draw_subs(fr, t)
    gk = 0
    if GLOW0 <= t < RESET + 6: gk = min(1, (t - GLOW0 + 1) / 4) * (1 if t < RESET else max(0, 1 - (t - RESET + 1) / 6)) * (.85 + .15 * math.sin(t / 2))
    glow(fr, gk)
    if GLOW0 <= t < RESET: sparkles(fr, t)
    # pets
    sp, cx, feet = petC(t); put_pet(fr, sp, cx, feet)
    sp, cx, feet = petB(t); put_pet(fr, sp, cx, feet)
    sp, cx, feet = petA(t); put_pet(fr, sp, cx, feet)
    mx, my = mug_pos(t, feet); paste(fr, MUG, mx, my)
    if t < WAKE - 2 or t >= RESET + 6 or (50 <= t < 82):
        for j in range(3):
            a = (t + j * 5) % 15
            s = STEAM[j % len(STEAM)]; f = [.6, .8, 1, 1, 1, .9, .8, .7, .6, .5, .4, 0, 0, 0, 0][a]
            if f: paste(fr, fit(s, f), mx - 12 + j * 12 + 3 * math.sin((t + j * 4) / 3), my - 40 - a * 4)
    if 0 <= t - WAKE < 5: paste(fr, fit(SPARK[0], [.5, .9, 1.1, .8, .5][t - WAKE]), A_X + 70, feet - 260)
    if GLOW0 <= t < RESET: confetti(fr, t - GLOW0)
    if GLOW0 + 3 <= t < RESET: tag_in(fr, t - GLOW0 - 3)
    elif RESET <= t < RESET + 3: paste(fr, fit(BUSY, (.75, .45, .2)[t - RESET]), BX, BUSY_Y)
    if GLOW0 + 6 <= t < GLOW0 + 9: paste(fr, BURST[t - GLOW0 - 6], BX, BUSY_Y)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    for r in range(4):
        k = t - DONE[r]
        if 0 <= k < 3: sh = ((0, 4), (2, -2), (-1, 1))[k]
    if 0 <= t - GLOW0 < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - GLOW0]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {GLOW0: .4, GLOW0 + 1: .18, GLOW0 + 2: .06}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))
def depurple(im):
    """NO purple, ever: any violet/magenta pixel is pushed to blue (cooler half) or red (warmer half)"""
    hsv = np.asarray(im.convert('HSV')).copy(); h = hsv[..., 0].astype(int) * 360 / 255
    m = (h > 250) & (h < 335) & (hsv[..., 1] > 60) & (hsv[..., 2] > 50)
    if m.any():
        hsv[..., 0] = np.where(m & (h < 292), int(222 * 255 / 360), np.where(m, int(352 * 255 / 360), hsv[..., 0]))
        im = Image.fromarray(hsv, 'HSV').convert('RGB')
    return im
BURST = [P.radial(640, 300, (255, 240, 190), a) for a in (170, 110, 50)]

def encode(src, out, size, mc):
    pal = HERE + '/work/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], check=True)
    print(os.path.basename(out), round(os.path.getsize(out) / 1e6, 2), 'MB')

KEY = (4, 16, 26, 40, 52, 64, 76, 92, 100, 108, 118, 132)
def contact(get, path):
    cs = Image.new('RGB', (4 * 384, 3 * 384))
    for i, f in enumerate(KEY): cs.paste(get(f).resize((384, 384), Image.LANCZOS), ((i % 4) * 384, (i // 4) * 384))
    cs.save(path)

if __name__ == '__main__':
    B = HERE + '/out/weirdcats-monday'
    print('panel', PANEL, 'frame', FRAME, 'tile', TILE.size, 'mug', MUG.size, 'steam', len(STEAM), 'pieces', len(PIECES), 'spark', len(SPARK), 'DONE', DONE)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact(render, HERE + '/work/preview-contact.png'); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'f':
        for f in sys.argv[2:]: render(int(f)).save(HERE + f'/work/f{int(f):03d}.png')
        sys.exit()
    out = HERE + '/frames'
    if not os.environ.get('ENC'):
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    encode(out, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    contact(lambda f: Image.open(f'{out}/{f:03d}.png'), B + '-contact.png')
