# 32M+ GIPHY views GIF "32-BIT UPGRADE".
# Night room, CRT TV on a cabinet + a small console. The TV shows a canonical Weird Cat face (pet 02) at 8-BIT (12 px),
# Cat A (07) blows into the cartridge and slams it in -> 16-BIT (24 px); Cat B (26) jumps and smacks the TV top ->
# 32-BIT (native sprite) -> the screen fills gold with 32M+ / GIPHY, then the milestone-standard title + caption
# (same title() as 27M-31M), burst, confetti, sparkles, cats celebrate; everything resets to 8-BIT for a seamless loop.
# Art = GPT Astra xhigh (gen/room.png, gen/props.png). Code only crops / scales / pastes / times; pets = site atlas cells.
import math, os, random, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); A = HERE + '/a/'; G = HERE + '/gen/'
sys.path.insert(0, 'D:/Claude Code/weirdcats-21m-giphy')
import compose21v2 as P
C14, CAP = P.C14, P.CAP
CAP.G['0'] = ['.####.', '##..##', '##..##', '##..##', '##..##', '##..##', '.####.']
CAP.G['-'] = ['.....', '.....', '.....', '#####', '#####', '.....', '.....']
W, FPS, N = 1024, 15, 144
YEL, GOLD, ORG, RED, WHT, TEAL = (255, 233, 0), (255, 196, 40), (255, 159, 10), (226, 30, 34), (255, 255, 255), (0, 214, 200)
INK = (24, 24, 30)

def fit(im, f): return im.resize((max(3, round(im.width * f)), max(3, round(im.height * f))), Image.NEAREST)
def tight(im): return im.crop(im.getchannel('A').getbbox())
def paste(fr, im, cx, cy): fr.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
def printed(text, u, col):
    m = P.grid_mask(text, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)
def q(im, k):
    a = im.getchannel('A'); o = im.convert('RGB').quantize(k, method=Image.MAXCOVERAGE, kmeans=4, dither=Image.NONE).convert('RGBA'); o.putalpha(a); return o

# ---------------- milestone-standard title + caption (same code as 27M / 28M / 31M) ----------------
def title(text, u, o=6):
    m = P.grid_mask(text, u); pad = 34; b = np.zeros((m.shape[0] + 2 * pad, m.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = m
    out = ndi.binary_dilation(b, np.ones((2 * o + 1, 2 * o + 1), bool))
    sh = Image.fromarray((out * 190).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))
    im = Image.new('RGBA', out.shape[::-1], (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay.putalpha(sh); im.alpha_composite(lay, (0, 10))
    a = np.asarray(im).copy(); a[out] = (6, 6, 10, 255); yy = np.arange(a.shape[0])[:, None]; sp = pad + 3 * u
    a[b & (yy < sp)] = (255, 233, 0, 255); a[b & (yy >= sp)] = (255, 159, 10, 255)
    hl = np.zeros_like(b)
    for y in range(pad, pad + m.shape[0], u):
        for x in range(pad, pad + m.shape[1], u):
            if b[y, x] and not b[y - 1, x] and not b[y, x - 1]: hl[y:y + u // 2, x:x + u // 2] = True
    a[hl] = (255, 255, 240, 255); return Image.fromarray(a)
TITLE = title('32M+', 25); CAPI = C14.cap
TITLE_Y = 34 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 24
TX, TY = W // 2, TITLE_Y
STRIP = 34; NSTRIP = math.ceil(TITLE.width / STRIP)
def title_flip(fr, k0, out=False):
    x0 = TX - TITLE.width // 2
    for s in range(NSTRIP):
        k = k0 - int(s * .35)
        if k < 0:
            if out: st = TITLE.crop((s * STRIP, 0, min(TITLE.width, (s + 1) * STRIP), TITLE.height)); fr.alpha_composite(st, (x0 + s * STRIP, round(TY - st.height / 2)))
            continue
        if out and k >= 2: continue
        st = TITLE.crop((s * STRIP, 0, min(TITLE.width, (s + 1) * STRIP), TITLE.height))
        if k < 2: st = st.resize((st.width, max(2, round(st.height * ((.65, .25) if out else (.25, .65))[k]))), Image.NEAREST)
        fr.alpha_composite(st, (x0 + s * STRIP, round(TY - st.height / 2)))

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
RAW = q(Image.open(G + 'room.png').convert('RGBA'), 32)
ra = np.asarray(RAW).copy(); S = W / RAW.width
def a2f(v): return round(v * S)
ROOM = RAW.resize((W, W), Image.NEAREST)
# console (+cable) cut out so it can sit in front of Cat A; the wall behind is rebuilt from its own clean row
CONB = (226, 812, 412, 889)
def cut(box):
    x0, y0, x1, y1 = box; src = ra[y0:y1, x0:x1].copy(); wall = np.repeat(ra[y0:y1, 120:121], x1 - x0, 1)
    diff = np.abs(src[..., :3].astype(int) - wall[..., :3].astype(int)).sum(-1) > 18
    m = ndi.binary_fill_holes(ndi.binary_closing(diff, iterations=2)); src[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(src)
CONSOLE = cut(CONB); CONSOLE = CONSOLE.resize((a2f(CONSOLE.width), a2f(CONSOLE.height)), Image.NEAREST); CON_XY = (a2f(CONB[0]), a2f(CONB[1]))
SLOT = (a2f(296), a2f(838))                                         # cartridge slot centre (final px)
CAB_TOP = a2f(890)
# screen mask (dark glass inside the TV), final px
_dk = ra[..., :3].astype(int).sum(-1)
_glass = (np.abs(ra[..., :3].astype(int) - np.array([19, 21, 24])).sum(-1) < 16)
_lab, _ = ndi.label(_glass); _g = ndi.binary_fill_holes(_lab == _lab[700, 600])
SCR = np.asarray(Image.fromarray((_g * 255).astype(np.uint8)).resize((W, W), Image.NEAREST)) > 0
SCR = ndi.binary_erosion(SCR, iterations=1)
_ys, _xs = np.where(SCR); SX0, SX1, SY0, SY1 = _xs.min(), _xs.max() + 1, _ys.min(), _ys.max() + 1; SW, SH = SX1 - SX0, SY1 - SY0
SCX, SCY = (SX0 + SX1) // 2, (SY0 + SY1) // 2
SMASK = Image.fromarray((SCR[SY0:SY1, SX0:SX1] * 255).astype(np.uint8))
GLARE = (a2f(468), a2f(608))
TV_TOP_R = (a2f(820), a2f(552))                                     # where Cat B hits

props = Image.open(G + 'props.png').convert('RGBA')
pa = np.asarray(props).copy(); pa[..., 3] = np.where(pa[..., 3] > 140, 255, 0)
# props sheet has a black glow background: key out near-black around the sprites
blk = pa[..., :3].astype(int).max(-1) < 40; pa[blk, 3] = 0
props = Image.fromarray(pa)
def sprite(box):
    sub = np.asarray(props.crop(box)).copy(); al = sub[..., 3] > 0
    lab, n = ndi.label(al); sizes = ndi.sum(al, lab, range(1, n + 1)); keep = lab == (np.argmax(sizes) + 1)
    keep = ndi.binary_fill_holes(keep)
    src = np.asarray(Image.open(G + 'props.png').convert('RGBA').crop(box)).copy(); src[..., 3] = np.where(keep, 255, 0)
    return tight(Image.fromarray(src))
CART = sprite((90, 60, 620, 570)); CART_T = sprite((820, 20, 1430, 620))
CART = CART.resize((64, round(CART.height * 64 / CART.width)), Image.BOX); CART_T = CART_T.resize((80, round(CART_T.height * 80 / CART_T.width)), Image.BOX)
def hardA(im): a = np.asarray(im).copy(); a[..., 3] = np.where(a[..., 3] > 120, 255, 0); return Image.fromarray(a)
CART, CART_T = hardA(CART), hardA(CART_T)
_lab, _n = ndi.label(np.asarray(props)[620:, :, 3] > 0)
PIECES, SPARK = [], []
for sl in ndi.find_objects(_lab):
    x0, x1, y0, y1 = sl[1].start, sl[1].stop, sl[0].start + 620, sl[0].stop + 620
    if (x1 - x0) * (y1 - y0) < 150: continue
    pc = props.crop((x0, y0, x1, y1)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    is_spark = any(abs(cx - sx) < 50 and abs(cy - sy) < 50 for sx, sy in ((362, 835), (888, 737), (968, 910), (1308, 925)))
    (SPARK if is_spark else PIECES).append(pc)
SPARK.sort(key=lambda s: -s.width * s.height)
PIECES = [fit(p, 26 / max(p.size)) for p in PIECES]
SPARK = [fit(s, 46 / max(s.size)) for s in SPARK]

# ---------------- TV picture: canonical pet 02 face at 12 px / 24 px / native ----------------
SCR_BG = (8, 40, 46)
_face = cell('02', 0, 0, 1); _bb = _face.getchannel('A').getbbox()
FACE = _face.crop((_bb[0], _bb[1], _bb[2], _bb[1] + round((_bb[2] - _bb[0]) * .78)))   # head + shoulders crop
def screen_pic(res):
    base = Image.new('RGBA', FACE.size, SCR_BG + (255,)); base.alpha_composite(FACE)
    if res: base = base.resize((res, max(2, round(res * FACE.height / FACE.width))), Image.BOX).resize(FACE.size, Image.NEAREST)
    big = base
    o = Image.new('RGBA', (SW, SH), SCR_BG + (255,)); o.alpha_composite(big, ((SW - big.width) // 2, SH - big.height + 2))
    return o
def scan(o, k=.72):
    a = np.asarray(o).astype(float); a[::3, :, :3] *= k; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def outlined(text, u, col):
    m = P.grid_mask(text, u); pad = u; b = np.zeros((m.shape[0] + 2 * pad, m.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = m
    out = ndi.binary_dilation(b, np.ones((2 * pad + 1, 2 * pad + 1), bool)); a = np.zeros(b.shape + (4,), np.uint8)
    a[out] = (6, 6, 10, 255); a[b] = col + (255,); return Image.fromarray(a)
LABEL = {k: outlined(k, 4, YEL) for k in ('8-BIT', '16-BIT', '32-BIT')}
def labelled(o, k):
    o = o.copy(); l = LABEL[k]; o.alpha_composite(l, (SW - l.width - 16, 12)); return o
PIC = {'8-BIT': scan(labelled(screen_pic(12), '8-BIT')), '16-BIT': scan(labelled(screen_pic(24), '16-BIT')),
       '32-BIT': scan(labelled(screen_pic(0), '32-BIT'), .86)}
def gold_screen():
    o = Image.new('RGBA', (SW, SH), GOLD + (255,)); d = ImageDraw.Draw(o)
    for i, c in enumerate([(214, 140, 20), (240, 170, 30)]): d.rectangle((i * 6, i * 6, SW - 1 - i * 6, SH - 1 - i * 6), outline=c, width=6)
    t = title('32M+', 7, 3); t = t.crop(t.getbbox()); o.alpha_composite(t, ((SW - t.width) // 2, SH // 2 - t.height + 18))
    g = outlined('GIPHY', 5, WHT); o.alpha_composite(g, ((SW - g.width) // 2, SH // 2 + 30)); return scan(o, .9)
GOLDS = gold_screen()
def static(seed):
    rs = np.random.RandomState(seed); v = rs.randint(0, 255, (SH // 4 + 1, SW // 4 + 1)).astype(np.uint8)
    v = np.repeat(np.repeat(v, 4, 0), 4, 1)[:SH, :SW]; a = np.stack([v * .9, v, v * .95, np.full_like(v, 255)], -1).astype(np.uint8)
    return scan(Image.fromarray(a), .6)
def glitch(o, seed, amt=24):
    rs = random.Random(seed); a = np.asarray(o).copy()
    for _ in range(7):
        y = rs.randrange(0, SH - 8); h = rs.randrange(4, 26); a[y:y + h] = np.roll(a[y:y + h], rs.randint(-amt, amt), 1)
    a[..., 0] = np.roll(a[..., 0], 5, 1); a[..., 2] = np.roll(a[..., 2], -4, 1)          # red / cyan split only
    return Image.fromarray(a)
def blit_screen(fr, img, shake=(0, 0)):
    m = SMASK; fr.paste(img.convert('RGB'), (SX0 + shake[0], SY0 + shake[1]), m)

# ---------------- timeline ----------------
LIFT, BLOW0, BLOW1, THROW, SLAM = 6, 12, 26, 28, 38        # Cat A: cartridge up, blow, throw, slam into the slot
JUMP, HIT = 56, 63                                          # Cat B: jump, smack TV top
GOLD_T = 78; REVEAL = 84
TITLE0 = REVEAL + 2; TITLE_DONE = TITLE0 + int(NSTRIP * .35) + 2
RESET = 124; TITLE_OUT = RESET - 4
POP = RESET + 4; BACK = POP + 10                            # cartridge pops out and returns to Cat A's paw

def screen_state(t):
    if t < SLAM or t >= RESET + 12: return '8-BIT'
    if t < HIT: return '16-BIT'
    if t < GOLD_T: return '32-BIT'
    if t < RESET: return 'GOLD'
    return 'GOLDOUT'

A_X, A_FEET = 140, CAB_TOP                     # Cat A on the cabinet top, behind the console
B_X, B_FEET = 846, 1010                        # Cat B on the floor, right of the cabinet
HAND = (A_X + 148, A_FEET - 168)               # cartridge held beside Cat A's mouth

def cart_pos(t):
    """returns (sprite, cx, cy, clip_y) or None"""
    if t >= BACK or t < LIFT:
        k = 1 if t < LIFT else 1
        return CART, HAND[0], HAND[1] + 4, None
    if t < THROW:
        wob = 3 * math.sin(t * 2.1) if BLOW0 <= t < BLOW1 else 0
        return CART_T, HAND[0] + wob, HAND[1], None
    if t < SLAM - 3:                                       # arc up and over into the slot
        u = (t - THROW) / (SLAM - 3 - THROW)
        x = HAND[0] + (SLOT[0] - HAND[0]) * u; y = HAND[1] + (SLOT[1] - 30 - HAND[1]) * u - 110 * math.sin(u * math.pi)
        return CART, x, y, None
    if t < POP:
        dy = [0, 14, 26, 32][min(3, t - (SLAM - 3))]
        return CART, SLOT[0], SLOT[1] - 30 + dy, SLOT[1] + 2
    u = (t - POP) / (BACK - POP)                          # pops out and flies back to Cat A
    x = SLOT[0] + (HAND[0] - SLOT[0]) * u; y = SLOT[1] - 6 + (HAND[1] + 4 - SLOT[1] + 6) * u - 120 * math.sin(u * math.pi)
    return CART, x, y, None

def petA(t):
    lean = 0
    if t < BLOW0: rc = anim([(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)], t, 3)
    elif t < BLOW1: rc = (6, 1) if (t // 2) % 2 else (6, 4)
    elif t < SLAM + 4: rc = (5, 0); lean = 10 if THROW <= t < SLAM else 0
    elif t < REVEAL: rc = anim([(6, 0), (6, 2), (6, 5)], t, 4)
    elif t < RESET: rc = anim([(8, 0), (8, 1), (8, 2), (8, 4), (8, 5)], t, 3)
    else: rc = anim([(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)], t, 3)
    hop = abs(math.sin((t - REVEAL) / 5 * math.pi)) * 24 if REVEAL + 4 <= t < RESET - 4 else 0
    if SLAM <= t < SLAM + 3: hop = [10, 4, 0][t - SLAM]
    return cell('07', *rc), A_X + lean, A_FEET - hop
def petB(t):
    x, feet = B_X, B_FEET
    if t < JUMP - 4: rc = anim([(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)], t + 5, 3)
    elif t < JUMP: rc = (3, 0); feet += [0, 6, 12, 14][t - (JUMP - 4)]            # crouch
    elif t < HIT + 9:                                                                  # jump up to the TV top, back down
        u = (t - JUMP) / (HIT + 9 - JUMP); up = math.sin(u * math.pi)
        x = B_X - 120 * up; feet = B_FEET - 420 * up; rc = (3, 3) if t < HIT else (4, 0)
    elif t < REVEAL: rc = anim([(0, 0), (0, 4)], t, 4)
    elif t < RESET: rc = anim([(8, 0), (8, 2), (8, 5), (8, 1)], t, 3)
    else: rc = anim([(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)], t + 5, 3)
    if REVEAL + 6 <= t < RESET - 4: feet -= abs(math.sin((t - REVEAL - 2) / 5 * math.pi)) * 24
    return cell('26', *rc), x, feet

def glow(r, a):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(10, 0, -1):
        rr = r * k / 10; d.ellipse((SCX - rr, SCY - rr * .9, SCX + rr, SCY + rr * .9), fill=GOLD + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(18))
GLOWS = {}
CONF = [(random.Random(i).uniform(40, 984), random.Random(i + 99).uniform(-500, -20), random.Random(i + 7).randrange(len(PIECES)),
         random.Random(i + 3).uniform(5, 11), random.Random(i + 5).uniform(-2, 2)) for i in range(80)]
_rot = {}
def piece(i, k):
    if (i, k) not in _rot: _rot[(i, k)] = PIECES[i].transpose([Image.FLIP_LEFT_RIGHT, Image.ROTATE_90, Image.FLIP_TOP_BOTTOM, Image.ROTATE_270][k]) if k < 4 else PIECES[i]
    return _rot[(i, k)]
def confetti(fr, age):
    for j, (x, y, i, vy, vx) in enumerate(CONF):
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -30 < yy < W: fr.alpha_composite(piece(i, ((age + j) // 2) % 5), (int(xx), int(yy)))
rs = random.Random(3232)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(16)]
SPK_C = [(SX0 - 30, SY0 + 10), (SX1 + 60, SY0 + 40), (SX0 - 24, SY1 - 30), (SX1 + 70, SY1 - 10), (SCX, SY0 - 70)]
def sparkles(fr, t):
    age = t - REVEAL
    for i, (x, y) in enumerate(SPK_C):
        ph = (age + i * 3) % 10
        if ph < 6: paste(fr, fit(SPARK[i % len(SPARK)], [.4, .6, .8, .8, .6, .4][ph]), x, y)
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: paste(fr, fit(SPARK[0], [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)]), p['x'], p['y'])
DUST = (200, 196, 186)
def dust(fr, t):                                   # little puffs out of the cartridge pins while Cat A blows
    d = ImageDraw.Draw(fr)
    for j in range(6):
        age = (t - BLOW0 + j * 2) % 8; rr = random.Random(j * 7 + (t - BLOW0 + j * 2) // 8)
        x = HAND[0] + 24 + age * 6 + rr.uniform(-4, 8); y = HAND[1] + 26 + age * 3 + rr.uniform(-10, 10); s = max(2, 8 - age)
        d.rectangle((x, y, x + s, y + s), fill=DUST + (255,))

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
SPK_HIT = None

def render(t):
    fr = ROOM.copy()
    if REVEAL - 4 <= t < RESET + 8:
        k = min(1, (t - REVEAL + 4) / 4) * (1 if t < RESET else max(0, 1 - (t - RESET) / 8))
        fr.alpha_composite(glow(300 + 22 * math.sin(t / 3), k))
    # TV picture
    st = screen_state(t)
    if st == 'GOLD':
        g = t - GOLD_T
        if g < 4:                                                   # gold wipes in from the centre
            base = PIC['32-BIT'].copy(); r = ease((g + 1) / 4); w_, h_ = max(2, round(SW * r)), max(2, round(SH * r))
            base.paste(GOLDS.crop(((SW - w_) // 2, (SH - h_) // 2, (SW + w_) // 2, (SH + h_) // 2)), ((SW - w_) // 2, (SH - h_) // 2)); img = base
        else: img = GOLDS
    elif st == 'GOLDOUT':
        g = t - RESET
        img = static(t) if g < 6 else glitch(PIC['8-BIT'], t, 18)
    else:
        img = PIC[st]
        if SLAM <= t < SLAM + 7: img = static(t) if t - SLAM in (1, 3) else glitch(PIC['16-BIT' if t - SLAM > 3 else '8-BIT'], t)
        if HIT <= t < HIT + 7: img = static(t) if t - HIT in (0, 2) else glitch(PIC['32-BIT' if t - HIT > 3 else '16-BIT'], t, 36)
        if t % 23 == 5 and st != '32-BIT': img = glitch(img, t, 6)
    blit_screen(fr, img)
    if st not in ('GOLD',): paste(fr, Image.new('RGBA', (5, 5), (240, 240, 240, 255)), *GLARE)
    if REVEAL <= t < RESET: sparkles(fr, t)
    # Cat A + cartridge + console in front
    sp, cx, feet = petA(t); put_pet(fr, sp, cx, feet)
    cs = cart_pos(t)
    if cs:
        im, x, y, clip = cs
        if clip is not None:
            top = round(y - im.height / 2); keep = max(0, min(im.height, clip - top))
            if keep > 2: fr.alpha_composite(im.crop((0, 0, im.width, keep)), (round(x - im.width / 2), top))
        else: paste(fr, im, x, y)
    if BLOW0 <= t < BLOW1: dust(fr, t)
    fr.alpha_composite(CONSOLE, CON_XY)
    if SLAM <= t < SLAM + 6 and t % 2 == 0: paste(fr, fit(SPARK[1 % len(SPARK)], .9), SLOT[0], SLOT[1] - 16)
    # Cat B
    sp, cx, feet = petB(t); put_pet(fr, sp, cx, feet)
    if HIT <= t < HIT + 5: paste(fr, fit(SPARK[0], [1.6, 1.3, 1, .7, .4][t - HIT]), TV_TOP_R[0] - 30, TV_TOP_R[1] - 6)
    if REVEAL <= t < RESET: confetti(fr, t - REVEAL)
    if TITLE0 <= t < TITLE_OUT: title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE <= t < TITLE_DONE + 3: paste(fr, BURST[t - TITLE_DONE], TX, TY)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: paste(fr, CAPI, W // 2, CAP_Y)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - SLAM < 4: sh = ((0, 7), (4, -3), (-2, 1), (1, 0))[t - SLAM]
    if 0 <= t - HIT < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - HIT]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {HIT: .55, HIT + 1: .25, HIT + 2: .08, TITLE_DONE: .45, TITLE_DONE + 1: .2, TITLE_DONE + 2: .06, GOLD_T + 1: .15}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))
def depurple(im):
    """NO purple, ever: any violet/magenta pixel (pet RGB fringes, pixelated 3D-glasses blends, caption icon) is
    pushed to blue (cooler half) or red (warmer half), keeping its saturation and value"""
    hsv = np.asarray(im.convert('HSV')).copy(); h = hsv[..., 0].astype(int) * 360 / 255
    m = (h > 250) & (h < 335) & (hsv[..., 1] > 60) & (hsv[..., 2] > 50)
    if m.any():
        hsv[..., 0] = np.where(m & (h < 292), int(222 * 255 / 360), np.where(m, int(352 * 255 / 360), hsv[..., 0]))
        im = Image.fromarray(hsv, 'HSV').convert('RGB')
    return im
BURST = [P.radial(640, 340, (255, 240, 190), a) for a in (200, 130, 60)]

def encode(src, out, size, mc):
    pal = HERE + '/work/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], check=True)
    print(os.path.basename(out), round(os.path.getsize(out) / 1e6, 2), 'MB')

KEY = (2, 16, 32, 39, 48, 60, 64, 72, 80, 96, 112, 132)
def contact(get, path):
    cs = Image.new('RGB', (4 * 384, 3 * 384))
    for i, f in enumerate(KEY): cs.paste(get(f).resize((384, 384), Image.LANCZOS), ((i % 4) * 384, (i // 4) * 384))
    cs.save(path)

if __name__ == '__main__':
    B = HERE + '/out/weirdcats-32m-32bit'
    print('screen', SX0, SY0, SW, SH, 'cart', CART.size, CART_T.size, 'pieces', len(PIECES), 'spark', len(SPARK), 'title', TITLE.size, 'CAP_Y', CAP_Y, 'TITLE_DONE', TITLE_DONE)
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact(render, HERE + '/work/preview-contact.png'); sys.exit()
    out = HERE + '/frames'
    if not os.environ.get('ENC'):
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    encode(out, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    contact(lambda f: Image.open(f'{out}/{f:03d}.png'), B + '-contact.png')
