# 40M+ GIPHY views GIF "TREE TOPPER" - same GPT standard and title block as compose39.py (39M/38M/37M lineage).
# All scene + cat art is GPT-6.3 Astra (canon lock: canon 12 climber, canon 24 on the floor, RGB Classic aura):
# 7 keyframes in ../keyframes/. Code only orders / holds the poses, whole-frame shakes, flashes, sparkle and
# confetti particles, the milestone title 40M+ + VIEWS ON GIPHY and the site logo. It never draws or warps a cat.
# 144 frames at 15 fps (9.6 s loop): temptation -> climbing -> star off -> tree topper -> timber -> crash ->
# 40M+ seal + title -> cut back to the upright tree.
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KF = HERE + '/../keyframes/'
LOGO = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.png') else r'D:\Downloads\WeirdCats_Memes_Iconicos_crossing\_shared\weirdcats-logo.png'
FFMPEG = r'C:\ffmpeg\bin\ffmpeg.exe'

src = open(HERE + '/compose33.py', encoding='utf-8').read()
src = src.split('# ---------------- pets ----------------')[0]
src = src.replace("Image.open(A + 'logo.png')", "Image.open(LOGO)")
src = src.replace("TITLE = title('33M+', 25)", "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\nTITLE = title('40M+', 25)")
g = {'__file__': HERE + '/compose33.py', 'LOGO': LOGO}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, RED, TEAL = g['W'], g['FPS'], g['YEL'], g['GOLD'], g['WHT'], g['RED'], g['TEAL']
TITLE, CAPI, MARK, title_flip, NSTRIP = g['TITLE'], g['CAPI'], g['MARK'], g['title_flip'], g['NSTRIP']
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
N = 144
GRN = (12, 180, 4)

def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)

rc = random.Random(4040)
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
        rr = r * k / 10; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=GOLD + (int(a * (1 - k / 11) * 70),))
    return im.filter(ImageFilter.GaussianBlur(16))

IM = {k: Image.open(KF + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 8)}

# ---------------- timeline ----------------
SEQ = [(1, 16), (2, 18), (3, 14), (4, 16), (5, 16), (6, 18), (7, 46)]   # (keyframe, frames) = 144
START = {}; t0 = 0
for k, n in SEQ: START[k] = t0; t0 += n
assert t0 == N
def art(t):
    for k, n in SEQ:
        if START[k] <= t < START[k] + n: return k
SEAL = (512, 460)                                    # 40M+ seal centre in KF7
STAR = START[3]; TIP = START[5]; CRASH = START[6]; END = START[7]
TITLE0 = END + 3; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = N - 10
rs = random.Random(4004)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(12)]

def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr

def render(t):
    k = art(t); fr = IM[k].copy(); sh = (0, 0)
    if k == 2: sh = ((-2, 0), (2, 0), (0, -1), (1, 1))[(t // 2) % 4]          # tree rustling as the cat climbs
    if 0 <= t - STAR < 4: sh = ((5, -3), (-4, 2), (2, -1), (0, 0))[t - STAR]   # swat
    if k == 4: sh = ((0, 0), (2, 0), (0, 0), (-2, 0))[(t // 3) % 4]          # wobbly on top
    if k == 5: sh = ((-3, 1), (3, -1), (-2, 2), (2, 0))[t % 4]                # TIMBER
    if 0 <= t - CRASH < 7: sh = ((0, 16), (10, -8), (-8, 6), (5, -3), (-3, 2), (1, -1), (0, 0))[t - CRASH]   # crash
    if 0 <= t - END < 6: sh = ((0, 10), (8, -6), (-6, 4), (4, -2), (-2, 1), (0, 0))[t - END]               # seal lands
    fr = roll(fr, sh)
    if k == 7:
        age = t - END; fr.alpha_composite(glow(*SEAL, 170 + 12 * math.sin(age / 2), 1))
        for i in range(8):
            ph = (age + i * 3) % 10
            sx = SEAL[0] + (-140, 140, -170, 170, -110, 120, -190, 190)[i]; sy = SEAL[1] + (-100, -90, 0, 10, 90, 80, -40, -50)[i]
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
    if t == 0: fr = Image.blend(fr, Image.new('RGBA', fr.size, (0, 0, 0, 255)), .7)          # cut back to the start
    fl = {CRASH: .45, CRASH + 1: .18, END: .6, END + 1: .28, END + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return fr.convert('RGB')

def encode(frames, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    inp = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{W}', '-framerate', str(FPS), '-i', '-']
    raw = b''.join(f.tobytes() for f in frames)
    subprocess.run([FFMPEG, '-v', 'error', '-y'] + inp + ['-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], input=raw, check=True)
    subprocess.run([FFMPEG, '-v', 'error', '-y'] + inp + ['-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], input=raw, check=True)
    os.remove(pal)

def contact(frames, fs, path):
    th = [frames[f].resize((384, 384), Image.LANCZOS) for f in fs]
    cs = Image.new('RGB', (384 * 4, 384 * ((len(th) + 3) // 4)), (0, 0, 0))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 384, (i // 4) * 384))
    cs.save(path, optimize=True)

KEY = [0, 10, 24, 38, 52, 66, 80, 92, 104, 112, 124, 140]
if __name__ == '__main__':
    O = HERE + '/..'; B = O + '/weirdcats-40m-tree'
    frames = [render(t) for t in range(N)]
    contact(frames, KEY, B + '-contact.png')
    if 'contact' in sys.argv: sys.exit()
    encode(frames, B + '-x640.gif', 640, int(os.environ.get('MC3', 80)))
    encode(frames, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    encode(frames, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
