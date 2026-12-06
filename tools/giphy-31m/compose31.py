# 31M+ GIPHY views GIF "THE MONTH RAN OUT". A tear-off wall calendar in a charcoal room. Cat 11 tears the days off
# (27, 28, 29, 30) faster and faster, reaches 31, the others stare, it tears 31 too: behind the last day is a gold
# page "31M+" with a GIPHY header. Shake, glow, confetti, VIEWS ON GIPHY. Then the torn pages fall back for the loop.
# Fully code-drawn pixel art; pets = original site atlas cells (09, 11, 13) at 1x, crisp. No purple anywhere.
import math, os, random, subprocess, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/a/'
W, FPS, N = 1024, 15, 144
U = 4                       # art pixel size of the code-drawn world
BG = (12, 13, 15); NAVY = (20, 28, 48); NAVY2 = (28, 38, 64); FLOOR = (18, 22, 34); FLOOR2 = (26, 32, 48)
YEL, GOLD, ORG, RED, WHT, LIME, TEAL, BLUE = (255, 233, 0), (255, 196, 40), (255, 159, 10), (238, 64, 52), (255, 255, 255), (100, 255, 0), (0, 214, 200), (60, 140, 255)
PAPER, PAPER2, INK = (246, 238, 222), (222, 210, 188), (24, 24, 30)

# ---------------- pixel font (2-unit stems, square corners) ----------------
F = {
'0': ['.####.', '##..##', '##.###', '######', '###.##', '##..##', '.####.'],
'1': ['..##..', '.###..', '..##..', '..##..', '..##..', '..##..', '.####.'],
'2': ['.####.', '##..##', '....##', '..###.', '.##...', '##....', '######'],
'3': ['#####.', '....##', '....##', '.####.', '....##', '....##', '#####.'],
'7': ['######', '....##', '...##.', '..##..', '.##...', '.##...', '.##...'],
'8': ['.####.', '##..##', '##..##', '.####.', '##..##', '##..##', '.####.'],
'9': ['.####.', '##..##', '##..##', '.#####', '....##', '....##', '.####.'],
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
'D': ['#####.', '##..##', '##..##', '##..##', '##..##', '##..##', '#####.'],
'C': ['.#####', '##....', '##....', '##....', '##....', '##....', '.#####'],
}
def grid(text):
    cols = []
    for i, ch in enumerate(text):
        if ch == ' ': cols.append(np.zeros((7, 3), bool))
        else: cols.append(np.array([[c == '#' for c in r] for r in F[ch]]))
        if i < len(text) - 1: cols.append(np.zeros((7, 1), bool))
    return np.concatenate(cols, 1)
def glyphs(text, u, col):
    g = grid(text); m = np.repeat(np.repeat(g, u, 0), u, 1)
    a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)

def title(text, u, col=YEL, o=None):
    """thin dark outline + soft drop shadow, no box"""
    o = o or max(3, u // 3)
    g = glyphs(text, u, col); pad = o * 2 + 18
    L = Image.new('RGBA', (g.width + pad * 2, g.height + pad * 2), (0, 0, 0, 0))
    a = Image.new('L', L.size, 0); a.paste(g.getchannel('A'), (pad, pad))
    out = a.filter(ImageFilter.MaxFilter(2 * o + 1))
    sh = out.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .55))
    sh2 = Image.new('L', L.size, 0); sh2.paste(sh, (0, 7))
    L.paste((0, 0, 0, 255), (0, 0), sh2)
    L.paste((8, 10, 18, 255), (0, 0), out)
    L.alpha_composite(g, (pad, pad)); return L

# ---------------- pets (site atlas cells, purple bubble outline -> teal) ----------------
_at = {}
def cell(pid, r, c):
    k = (pid, r, c)
    if k not in _at:
        f = A + (f'weird-cats-{pid}-laptop.webp' if pid != '09' else 'weird-cats-09-laptop-test.webp')
        a = np.asarray(Image.open(f).convert('RGBA').crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))).copy()
        cc = a[..., :3].astype(int); R, G_, B = cc[..., 0], cc[..., 1], cc[..., 2]
        m = (B > R + 25) & (R > G_ + 15) & (B > 90) & (a[..., 3] > 0); a[m, :3] = TEAL
        _at[k] = Image.fromarray(a)
    return _at[k]
def anim(seq, t, every=3): return seq[(t // every) % len(seq)]

# ---------------- room (drawn at 256 then x4 nearest) ----------------
def room():
    s = W // U; im = Image.new('RGB', (s, s), BG); d = ImageDraw.Draw(im)
    for y in range(0, 206, 10):                                         # dark wall panels
        off = 0 if (y // 10) % 2 == 0 else 10
        for x in range(-20, s, 20): d.rectangle((x + off, y, x + off + 18, y + 8), fill=(19, 22, 30))
    d.rectangle((0, 206, s, s), fill=FLOOR)                              # floor
    for y in (214, 226, 242): d.line((0, y, s, y), fill=FLOOR2)
    d.rectangle((0, 204, s, 206), fill=NAVY2)                            # skirting
    d.rectangle((45, 138, 95, 150), fill=(58, 44, 34)); d.rectangle((45, 150, 95, 152), fill=(36, 28, 22))  # stool top
    for x in (49, 89): d.rectangle((x, 152, x + 2, 205), fill=(46, 34, 26))
    d.rectangle((49, 178, 91, 180), fill=(46, 34, 26))
    d.rectangle((204, 40, 236, 70), fill=NAVY); d.rectangle((206, 42, 234, 68), fill=(14, 20, 36))  # small window
    d.line((220, 42, 220, 68), fill=NAVY); d.line((206, 55, 234, 55), fill=NAVY)
    for (x, y) in ((210, 46), (228, 60), (214, 63), (231, 45)): d.point((x, y), fill=(200, 210, 255))
    return im.resize((W, W), Image.NEAREST).convert('RGBA')
ROOM = room()

# ---------------- calendar ----------------
CX0, CY0, CW, CH = 380, 140, 372, 440          # whole calendar box (final px)
HDR = 72                                       # header height
PX0, PY0, PW, PH = CX0 + 12, CY0 + HDR, CW - 24, CH - HDR - 24
def board():
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((CX0 + 12, CY0 + 12, CX0 + CW + 12, CY0 + CH + 12), fill=(0, 0, 0, 110))      # hard shadow
    d.rectangle((CX0, CY0, CX0 + CW, CY0 + CH), fill=(60, 44, 32, 255))                          # cardboard back
    d.rectangle((CX0 + 4, CY0 + 4, CX0 + CW - 4, CY0 + CH - 4), fill=(84, 62, 44, 255))
    return im
BOARD = board()
def header(text, col=RED):
    im = Image.new('RGBA', (CW, HDR + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 8, CW, HDR + 8), fill=col + (255,)); d.rectangle((0, HDR + 4, CW, HDR + 8), fill=tuple(int(v * .7) for v in col) + (255,))
    for x in (56, CW - 76): d.rectangle((x, 0, x + 20, 24), fill=(170, 176, 190, 255)); d.rectangle((x + 4, 4, x + 16, 20), fill=(40, 44, 56, 255))
    g = glyphs(text, 6, WHT); im.alpha_composite(g, ((CW - g.width) // 2, 8 + (HDR - g.height) // 2 + 2)); return im
HDR_DEC = header('DEC'); HDR_GIF = header('GIPHY', (20, 24, 34))
def page(day, special=False):
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if not special:
        d.rectangle((0, 0, PW - 1, PH - 1), fill=PAPER + (255,)); d.rectangle((0, PH - 8, PW - 1, PH - 1), fill=PAPER2 + (255,))
        for x in range(0, PW, 16): d.rectangle((x, 0, x + 7, 7), fill=PAPER2 + (255,))   # perforation
        g = glyphs(str(day), 20, INK if day != 31 else RED); im.alpha_composite(g, ((PW - g.width) // 2, 40))
    else:
        d.rectangle((0, 0, PW - 1, PH - 1), fill=(16, 22, 38, 255)); d.rectangle((0, PH - 8, PW - 1, PH - 1), fill=(10, 14, 26, 255))
    return im
PAGES = {k: page(k) for k in (27, 28, 29, 30, 31)}
SPECIAL = page(0, True)
GOLDTXT = title('31M+', 12, GOLD, 3)
VIEWS_SMALL = glyphs('VIEWS', 7, (255, 255, 255))
VIEWS = title('VIEWS ON GIPHY', 8, WHT, 3)
LOGO = Image.open(A + 'weird-cats-logo-2026.png').convert('RGBA'); LOGO = LOGO.resize((250, round(LOGO.height * 250 / LOGO.width)), Image.LANCZOS)

TEARS = [14, 30, 43, 53, 80]           # frame each top page leaves (27,28,29,30,31)
REVEAL = TEARS[-1]
RESET = 126                            # pages fly back for the loop
def top_day(t):
    k = sum(1 for x in TEARS if t >= x); return [27, 28, 29, 30, 31, None][k]

def flying(fr, day, age, seed):
    """a torn page: snaps up-left, spins, falls with gravity"""
    rnd = random.Random(seed); vx = -20 - rnd.random() * 6; vy = -14 - rnd.random() * 5; spin = -14 - rnd.random() * 10
    x = PX0 + PW / 2 + vx * age; y = PY0 + PH / 2 + vy * age + 3.2 * age * age
    if y > W + 300: return
    p = PAGES[day].rotate(spin * age, resample=Image.NEAREST, expand=True)
    sc = max(.4, 1 - age * .06); p = p.resize((max(4, int(p.width * sc)), max(4, int(p.height * sc))), Image.NEAREST)
    fr.alpha_composite(p, (int(x - p.width / 2), int(y - p.height / 2)))

def glow(r, a):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = CX0 + CW // 2, CY0 + CH // 2
    for k in range(10, 0, -1):
        rr = r * k / 10; d.ellipse((cx - rr, cy - rr * .9, cx + rr, cy + rr * .9), fill=GOLD + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(18))

CONF = [(random.Random(i).uniform(60, 964), random.Random(i + 99).uniform(-500, -20), random.Random(i + 7).choice([YEL, TEAL, RED, ORG, LIME, WHT, BLUE, GOLD]),
         random.Random(i + 3).uniform(5, 11), random.Random(i + 5).uniform(-2, 2), random.Random(i + 11).choice([(8, 8), (12, 6), (6, 12)])) for i in range(90)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)

# ---------------- pets: poses ----------------
FRONT0 = [(0, 0), (0, 2), (0, 4), (0, 5), (0, 6)]
def pet11(t):                       # on the stool, tears the pages
    hop = 0
    for x in TEARS:
        q = t - (x - 4)
        if 0 <= q < 8: hop = max(hop, math.sin(q / 8 * math.pi) * 34)
    if t < REVEAL + 2: rc = anim([(1, 0), (1, 1), (1, 3), (1, 4), (1, 6)], t, 3)
    elif t < REVEAL + 14: rc = (5, 0)
    elif t < RESET: rc = anim([(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5)], t, 3)
    else: rc = anim([(1, 0), (1, 1), (1, 3)], t, 3)
    return cell('11', *rc), 282, 560 - hop
def pet13(t):                       # watching the numbers on the laptop
    if t < TEARS[3] + 4: rc = anim([(7, c) for c in range(6)], t, 2)
    elif t < REVEAL: rc = anim([(6, c) for c in range(6)], t, 3)
    elif t < RESET: rc = anim([(8, c) for c in range(6)], t, 3)
    else: rc = anim([(7, c) for c in range(6)], t, 2)
    hop = abs(math.sin((t - REVEAL) / 5 * math.pi)) * 22 if REVEAL + 6 <= t < RESET - 6 else 0
    return cell('13', *rc), 840, 812 - hop
def pet09(t):
    if t < TEARS[2]: rc = anim(FRONT0, t, 3)
    elif t < TEARS[4]: rc = (5, 0) if t < TEARS[3] + 6 else anim([(6, 0), (6, 2), (6, 5)], t, 4)
    elif t < RESET: rc = anim([(8, c) for c in range(6)], t, 3)
    else: rc = anim(FRONT0, t, 3)
    hop = abs(math.sin((t - REVEAL - 3) / 5 * math.pi)) * 22 if REVEAL + 8 <= t < RESET - 6 else 0
    return cell('09', *rc), 170, 812 - hop

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def render(t):
    fr = ROOM.copy()
    if REVEAL <= t < RESET + 8:
        k = min(1, (t - REVEAL) / 4) * (1 if t < RESET else max(0, 1 - (t - RESET) / 8))
        fr.alpha_composite(glow(420 + 30 * math.sin(t / 3), k))
    fr.alpha_composite(BOARD)
    top = top_day(t)
    # page stack (from 31 down) and the special page under all of them
    fr.alpha_composite(SPECIAL, (PX0, PY0))
    if top is None and t < RESET + 4:
        k = ease((t - REVEAL) / 5); sc = 1.9 - .9 * k
        g = GOLDTXT.resize((int(GOLDTXT.width * sc), int(GOLDTXT.height * sc)), Image.NEAREST)
        fr.alpha_composite(g, (PX0 + PW // 2 - g.width // 2, PY0 + PH // 2 - g.height // 2))
    # after RESET the torn pages slide back down onto the board, 27 last, then loop
    if t >= RESET:
        back = min(5, (t - RESET) // 4 + 1)
        for day in [31, 30, 29, 28, 27][:back]:
            fr.alpha_composite(PAGES[day], (PX0, PY0))
    elif top is not None:
        fr.alpha_composite(PAGES[top], (PX0, PY0))
        if top < 31:                                   # thickness of the remaining stack
            d = ImageDraw.Draw(fr); n = 31 - top
            for i in range(n): d.rectangle((PX0 + 2, PY0 + PH + i * 4, PX0 + PW - 2, PY0 + PH + i * 4 + 2), fill=PAPER2)
    fr.alpha_composite(HDR_GIF if (top is None and t < RESET) else HDR_DEC, (CX0, CY0 - 8))
    for day, x in zip([27, 28, 29, 30, 31], TEARS):
        if x <= t < RESET: flying(fr, day, t - x, day)
    # pets
    for f in (pet09, pet11, pet13):
        sp, cx, cy = f(t); fr.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))
    if REVEAL <= t < RESET: confetti(fr, t - REVEAL)
    # title under the calendar
    if REVEAL + 3 <= t < RESET + 6:
        k = ease((t - REVEAL - 3) / 5); a = 1 if t < RESET else max(0, 1 - (t - RESET) / 6)
        v = VIEWS.copy(); v.putalpha(v.getchannel('A').point(lambda p: int(p * a)))
        sc = 1.5 - .5 * k; v = v.resize((int(v.width * sc), int(v.height * sc)), Image.NEAREST)
        fr.alpha_composite(v, (W // 2 - v.width // 2, 936 - v.height // 2))
    fr.alpha_composite(LOGO, (26, 22))
    # shake on every tear, big one on the reveal
    sh = 0
    for x in TEARS[:-1]:
        if 0 <= t - x < 3: sh = 5
    if 0 <= t - REVEAL < 7: sh = [18, -14, 11, -8, 6, -3, 1][t - REVEAL]
    if sh:
        o = Image.new('RGBA', (W, W), BG + (255,)); o.alpha_composite(fr, (sh, -abs(sh) // 2)); fr = o
    return fr.convert('RGB')

def encode(src, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', pal], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{src}/%03d.png', '-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        fs = [int(x) for x in sys.argv[2].split(',')]
        th = [render(f).resize((341, 341), Image.LANCZOS) for f in fs]
        cs = Image.new('RGB', (341 * 4, 341 * ((len(th) + 3) // 4)), (0, 0, 0))
        for i, im in enumerate(th): cs.paste(im, ((i % 4) * 341, (i // 4) * 341))
        cs.save(HERE + '/out/contact.png'); sys.exit()
    out = HERE + '/frames'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for t in range(N): render(t).save(f'{out}/{t:03d}.png')
    encode(out, HERE + '/out/weirdcats-31m-calendar-gpt.gif', 1024, 128)
    encode(out, HERE + '/out/weirdcats-31m-calendar-x.gif', 720, 96)
    for f in os.listdir(HERE + '/out'):
        if f.endswith('.gif'): print(f, round(os.path.getsize(HERE + '/out/' + f) / 1e6, 2), 'MB')
