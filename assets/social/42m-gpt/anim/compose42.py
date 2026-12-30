# 42M+ GIPHY views GIF "LIQUID" (viral 'cats are liquid'). Same GPT standard and title block as compose40.py.
# All scene + cat art is GPT-6.3 Astra (canon lock: canon 21 pours into the jar, canon 27 stuck in a tumbler, RGB aura):
# 5 keyframes in ../keyframes/. Code only orders / holds the poses, whole-frame bumps, flashes, glow, sparkles,
# confetti, the milestone title 42M+ + VIEWS ON GIPHY and the site logo. It never draws or warps a cat.
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KF = HERE + '/../keyframes/'
src = open(HERE + '/compose33.py', encoding='utf-8').read().split('# ---------------- pets ----------------')[0]
src = src.replace("TITLE = title('33M+', 25)", "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\nF['2'] = ['.####.', '##..##', '....##', '...##.', '..##..', '.##...', '######']\nTITLE = title('42M+', 25)")
g = {'__file__': HERE + '/compose33.py'}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, RED, TEAL = g['W'], g['FPS'], g['YEL'], g['GOLD'], g['WHT'], g['RED'], g['TEAL']
TITLE, CAPI, MARK, title_flip, NSTRIP = g['TITLE'], g['CAPI'], g['MARK'], g['title_flip'], g['NSTRIP']
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
N = 144; GRN = (12, 180, 4)
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
rc = random.Random(4242)
CCOL = [GOLD, YEL, TEAL, RED, WHT, GRN]
CONF = [(rc.uniform(0, W), rc.uniform(-500, 0), rc.choice(CCOL), rc.uniform(9, 15), rc.uniform(-2, 2), rc.choice([(8, 16), (12, 8), (8, 8)])) for _ in range(70)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)
def glow(cx, cy, r, a):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(10, 0, -1):
        rr = r * k / 10; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=GOLD + (int(a * (1 - k / 11) * 60),))
    return im.filter(ImageFilter.GaussianBlur(16))
IM = {k: Image.open(KF + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 6)}
SEQ = [(1, 22), (2, 22), (3, 20), (4, 26), (5, 54)]
START = {}; t0 = 0
for k, n in SEQ: START[k] = t0; t0 += n
assert t0 == N
def art(t):
    for k, n in SEQ:
        if START[k] <= t < START[k] + n: return k
JAR = (510, 810)
POUR, PLOP, STUCK, END = START[2], START[3], START[4], START[5]
TITLE0 = END + 3; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = N - 10
rs = random.Random(4002)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(12)]
def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr
def render(t):
    k = art(t); fr = IM[k].copy(); sh = (0, 0)
    if k == 1 and t > 12: sh = ((0, 0), (1, 0))[(t // 3) % 2]                      # tension before the dive
    if k == 2: sh = ((0, 0), (-1, 1), (0, 2), (1, 1))[(t // 2) % 4]                  # glug glug: squeezing through the neck
    if 0 <= t - PLOP < 5: sh = ((0, 12), (0, -6), (0, 3), (0, -1), (0, 0))[t - PLOP]  # plop: perfect fit
    if 0 <= t - STUCK < 6: sh = ((0, 10), (6, -4), (-5, 3), (3, -2), (-1, 1), (0, 0))[t - STUCK]   # stuck in the tumbler
    elif k == 4: sh = ((0, 0), (2, 0), (0, 0), (-2, 0))[(t // 2) % 4] if (t // 8) % 2 else (0, 0)  # struggling
    if 0 <= t - END < 6: sh = ((0, 10), (8, -6), (-6, 4), (4, -2), (-2, 1), (0, 0))[t - END]
    fr = roll(fr, sh)
    if k == 5:
        age = t - END; fr.alpha_composite(glow(*JAR, 190 + 14 * math.sin(age / 2), 1))
        for i in range(8):
            ph = (age + i * 3) % 10
            sx = JAR[0] + (-150, 150, -190, 190, -120, 130, -210, 210)[i]; sy = JAR[1] + (-170, -160, -60, -50, 40, 30, -110, -120)[i]
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
        confetti(fr, age)
    if TITLE0 <= t < TITLE_OUT: title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    if 0 <= t - TITLE_DONE < 4: fr = roll(fr, ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE])
    if t == 0: fr = Image.blend(fr, Image.new('RGBA', fr.size, (0, 0, 0, 255)), .7)
    fl = {PLOP: .3, PLOP + 1: .1, END: .6, END + 1: .28, END + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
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
KEY = [5, 25, 46, 66, 70, 92, 104, 112, 124, 132, 138, 143]
if __name__ == '__main__':
    O = HERE + '/..'; B = O + '/weirdcats-42m-liquid'
    frames = [render(t) for t in range(N)]
    contact(frames, KEY, B + '-contact.png')
    if 'contact' in sys.argv: sys.exit()
    encode(frames, B + '-x640.gif', 640, 80); encode(frames, B + '-x.gif', 720, 96); encode(frames, B + '-1024.gif', 1024, 128)
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
