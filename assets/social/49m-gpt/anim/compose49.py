# 49M+ GIPHY views SPECIAL GIF "THE WALL" (viral toilet-paper wall challenge; channel jumped 46M -> 49M+).
# All scene + cat art is GPT-6.3 Astra (canon lock: canon 2 jumps, canon 5 judges, RGB aura): 5 keyframes in ../keyframes/.
# Code only holds the poses, whole-frame bumps, a height tag next to the wall (46 -> 47/48 struck out -> 49), a camera tilt
# that makes room for the title, glow, sparkles, confetti, the milestone title 49M+ + VIEWS ON GIPHY and the site logo.
# It never draws or warps a cat.
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KF = HERE + '/../keyframes/'
src = open(HERE + '/compose33.py', encoding='utf-8').read().split('# ---------------- pets ----------------')[0]
src = src.replace("TITLE = title('33M+', 25)",
    "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\n"
    "F['7'] = ['######', '....##', '...##.', '..##..', '.##...', '.##...', '.##...']\n"
    "F['8'] = ['.####.', '##..##', '##..##', '.####.', '##..##', '##..##', '.####.']\n"
    "F['9'] = ['.####.', '##..##', '##..##', '.#####', '....##', '....##', '.####.']\n"
    "TITLE = title('49M+', 22)")
g = {'__file__': HERE + '/compose33.py'}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, RED, TEAL = g['W'], g['FPS'], g['YEL'], g['GOLD'], g['WHT'], g['RED'], g['TEAL']
TITLE, CAPI, MARK, title_flip, NSTRIP, glyphs, outlined = g['TITLE'], g['CAPI'], g['MARK'], g['title_flip'], g['NSTRIP'], g['glyphs'], g['outlined']
N = 150; GRN = (12, 180, 4)
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
rc = random.Random(4949)
CCOL = [GOLD, YEL, TEAL, RED, WHT, GRN]
CONF = [(rc.uniform(0, W), rc.uniform(-500, 0), rc.choice(CCOL), rc.uniform(9, 15), rc.uniform(-2, 2), rc.choice([(8, 16), (12, 8), (8, 8)])) for _ in range(70)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)
def glow(cx, cy, r, a, col=GOLD):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(10, 0, -1):
        rr = r * k / 10; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(16))
IM = {k: Image.open(KF + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 6)}
SEQ = [(1, 24), (2, 28), (3, 20), (4, 22), (5, 56)]
START = {}; t0 = 0
for k, n in SEQ: START[k] = t0; t0 += n
assert t0 == N
def art(t):
    for k, n in SEQ:
        if START[k] <= t < START[k] + n: return k
# ---- height tag: a little white card with a pixel number, pinned right of the top of the wall ----
WALL_TOP = {1: 662, 2: 516, 3: 400, 4: 396}
TAGS = {}
def tag(txt, col, strike=False):
    key = (txt, col, strike)
    if key not in TAGS:
        gl = glyphs(txt, 5, col); pw, ph = gl.width + 24, gl.height + 20
        card = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rectangle((0, 0, pw - 1, ph - 1), fill=(244, 240, 226, 255)); card.alpha_composite(gl, (12, 10))
        if strike: d.rectangle((4, ph // 2 - 3, pw - 5, ph // 2 + 2), fill=RED + (255,))
        TAGS[key] = outlined(card, 3)
    return TAGS[key]
INK = (30, 34, 48)
def height_tag(fr, t, k):
    if k == 5: return
    if k == 1: im = tag('46', INK)
    elif k == 2:
        a = t - START[2]                                   # wall shoots up: 47 and 48 get crossed out, lands on 49
        if a < 7: im = tag('47', INK, a >= 4)
        elif a < 14: im = tag('48', INK, a >= 11)
        else: im = tag('49', RED)
    else: im = tag('49', RED if (t // 3) % 2 or k == 3 else GOLD)
    y = WALL_TOP[k] - 6; x = 628
    if k == 2 and (t - START[2]) in (0, 7, 14): y -= 8          # little pop on each change
    fr.alpha_composite(im, (x, y))
def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr
def tilt(fr, dy):
    """camera tilts up: art slides down by dy, top filled with the wall's own top row (flat dark navy)"""
    if dy <= 0: return fr
    a = np.asarray(fr); top = np.repeat(np.asarray(IM[5])[:1], dy, 0)
    return Image.fromarray(np.concatenate([top, a[:W - dy]], 0))
TILT = 130
def tilt_at(t):
    s = START[5] - 6
    if t < s: return 0
    p = min(1, (t - s) / 10); return int(TILT * (1 - (1 - p) ** 3))
TITLE_Y = 40 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
g['TY'] = TITLE_Y
TITLE0 = START[5] + 6; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = N - 10
rs = random.Random(4909)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 280)) for j in range(12)]
CAT5 = (512, 300)                                   # cat A on top of the gold wall in kf_5 (before tilt)
def render(t):
    k = art(t); fr = IM[k].copy(); sh = (0, 0)
    height_tag(fr, t, k)
    if k == 1: sh = ((0, 0), (0, -3), (0, -4), (0, -2))[(t // 3) % 4]              # easy hop bob
    if k == 2:
        a = t - START[2]; sh = ((0, 0), (2, 0), (0, 0), (-2, 0))[(a // 2) % 4] if a >= 14 else (0, 0)  # butt wiggle
    if k == 3: sh = ((0, -4), (0, -7), (0, -8), (0, -6))[((t - START[3]) // 2) % 4]  # airborne
    for s, seq in ((START[2], ((0, 6), (3, -2), (-2, 1), (0, 0))), (START[3], ((0, 10), (6, -4), (-5, 3), (2, -1), (0, 0))),
                   (START[4], ((0, 14), (8, -6), (-6, 4), (4, -2), (-2, 1), (0, 0))), (START[5], ((0, 8), (4, -3), (-3, 2), (0, 0)))):
        if 0 <= t - s < len(seq): sh = seq[t - s]
    fr = roll(fr, sh)
    if k == 5:
        age = t - START[5]; fr.alpha_composite(glow(CAT5[0], 560, 300 + 16 * math.sin(age / 2), 1))
        for i in range(8):
            ph = (age + i * 3) % 10
            sx = CAT5[0] + (-230, 200, -260, 240, -190, 170, -280, 220)[i]; sy = 560 + (-260, -230, -110, -90, 20, 60, 160, 170)[i]
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
        confetti(fr, age)
    fr = tilt(fr, tilt_at(t))
    if TITLE0 <= t < TITLE_OUT: title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    if 0 <= t - TITLE_DONE < 4: fr = roll(fr, ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE])
    if t == 0: fr = Image.blend(fr, Image.new('RGBA', fr.size, (0, 0, 0, 255)), .7)
    fl = {START[4]: .3, START[5]: .6, START[5] + 1: .28, START[5] + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return fr.convert('RGB')
def encode(frames, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    inp = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{W}', '-framerate', str(FPS), '-i', '-']
    raw = b''.join(f.tobytes() for f in frames)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], input=raw, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], input=raw, check=True); os.remove(pal)
def contact(frames, fs, path):
    th = [frames[f].resize((384, 384), Image.LANCZOS) for f in fs]
    cs = Image.new('RGB', (384 * 4, 384 * ((len(th) + 3) // 4)), (0, 0, 0))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 384, (i // 4) * 384))
    cs.save(path, optimize=True)
KEY = [4, 20, 26, 33, 42, 55, 68, 78, 92, 104, 120, 142]
if __name__ == '__main__':
    O = HERE + '/..'; B = O + '/weirdcats-49m-wall'
    frames = [render(t) for t in range(N)]
    contact(frames, KEY, B + '-contact.png')
    if 'contact' in sys.argv: sys.exit()
    encode(frames, B + '-x640.gif', 640, 80); encode(frames, B + '-x.gif', 720, 96); encode(frames, B + '-1024.gif', 1024, 128)
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
