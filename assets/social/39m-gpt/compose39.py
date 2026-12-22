# 39M+ GIPHY views GIF "ALMOST" - same GPT standard and title block as compose38.py (37M/36M/33M lineage).
# All scene + cat art is GPT-6.3 Astra (canon lock: canon 17 jumper, canon 26 on the counter, RGB Classic aura):
# 8 keyframes in ../keyframes/. Code only orders / holds the poses, whole-frame shakes, flashes, sparkle and
# confetti particles, the milestone title 39M+ + VIEWS ON GIPHY, the site logo and the depurple pass.
# 144 frames at 15 fps (9.6 s loop): wiggle -> leap -> hang -> slip -> "meant to do that" -> unimpressed ->
# push the plaque -> plaque shines + title -> cut back to the wiggle.
# Frames stay in memory and are piped to ffmpeg (no frames folder: the disk is nearly full).
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KF = HERE + '/../keyframes/'
sys.path.insert(0, HERE)
LOGO = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.png') else r'D:\Downloads\WeirdCats_Memes_Iconicos_crossing\_shared\weirdcats-logo.png'

# compose33 loads its logo at import from a/logo.png: point it at the local site logo instead.
src = open(HERE + '/compose33.py', encoding='utf-8').read()
src = src.split('# ---------------- pets ----------------')[0]
src = src.replace("Image.open(A + 'logo.png')", "Image.open(LOGO)")
src = src.replace("TITLE = title('33M+', 25)", "F['9'] = ['.####.', '##..##', '##..##', '.#####', '....##', '....##', '.####.']\nTITLE = title('39M+', 25)")
g = {'__file__': HERE + '/compose33.py', 'LOGO': LOGO}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, RED, TEAL = g['W'], g['FPS'], g['YEL'], g['GOLD'], g['WHT'], g['RED'], g['TEAL']
TITLE, CAPI, MARK, title_flip, NSTRIP = g['TITLE'], g['CAPI'], g['MARK'], g['title_flip'], g['NSTRIP']
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
N = 144

def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)

rc = random.Random(3939)
CCOL = [GOLD, YEL, TEAL, RED, WHT]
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

IM = {k: Image.open(KF + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 9)}

# ---------------- timeline ----------------
SEQ = [(1, 16), (2, 7), (3, 15), (4, 10), (5, 20), (6, 18), (7, 16), (8, 42)]   # (keyframe, frames) = 144
START = {}; t0 = 0
for k, n in SEQ: START[k] = t0; t0 += n
assert t0 == N
def art(t):
    for k, n in SEQ:
        if START[k] <= t < START[k] + n: return k
PLQ7 = (590, 560); PLQ8 = (580, 552)               # plaque centre in KF7 / KF8
LAND = START[5]; PUSH = START[7]; END = START[8]
TITLE0 = END + 3; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = N - 10
rs = random.Random(3333)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(12)]

def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr

def render(t):
    k = art(t); fr = IM[k].copy(); sh = (0, 0)
    if k == 1 and (t // 2) % 2: sh = (0, 0)                       # hold the crouch
    if k == 3: sh = ((-3, 0), (3, 0), (0, -2), (2, 1))[t % 4]     # scrabbling on the ledge
    if k == 4: sh = (0, (t - START[4]) // 3)                      # sliding down
    if 0 <= t - LAND < 6: sh = ((0, 14), (0, -8), (0, 5), (0, -3), (0, 1), (0, 0))[t - LAND]   # thud
    if 0 <= t - END < 6: sh = ((0, 10), (8, -6), (-6, 4), (4, -2), (-2, 1), (0, 0))[t - END]   # plaque drop
    fr = roll(fr, sh)
    if k == 7:                                                    # plaque starts to shine
        a = (t - PUSH) / SEQ[6][1]; fr.alpha_composite(glow(*PLQ7, 90 + 40 * a, .5 + .5 * a))
        for i in range(4):
            ph = (t - PUSH + i * 3) % 8
            if ph < 5: spark(fr, PLQ7[0] + (-70, 70, -50, 60)[i], PLQ7[1] + (-50, -40, 40, 30)[i], [.4, .6, .8, .6, .4][ph], [WHT, YEL][i % 2])
    if k == 8:
        age = t - END; fr.alpha_composite(glow(*PLQ8, 170 + 12 * math.sin(age / 2), 1))
        for i in range(8):
            ph = (age + i * 3) % 10
            sx = PLQ8[0] + (-120, 120, -150, 150, -90, 100, -170, 170)[i]; sy = PLQ8[1] + (-90, -80, 0, 10, 80, 70, -30, -40)[i]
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
    fl = {END: .6, END + 1: .28, END + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return fr.convert('RGB')

def encode(frames, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=neighbor,' if size != W else ''
    inp = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{W}', '-framerate', str(FPS), '-i', '-']
    raw = b''.join(f.tobytes() for f in frames)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], input=raw, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], input=raw, check=True)
    os.remove(pal)

def contact(frames, fs, path):
    th = [frames[f].resize((384, 384), Image.LANCZOS) for f in fs]
    cs = Image.new('RGB', (384 * 4, 384 * ((len(th) + 3) // 4)), (0, 0, 0))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 384, (i // 4) * 384))
    cs.save(path, optimize=True)

KEY = [0, 10, 18, 28, 40, 52, 72, 92, 104, 112, 124, 140]
if __name__ == '__main__':
    O = HERE + '/..'; B = O + '/weirdcats-39m-almost'
    frames = [render(t) for t in range(N)]
    contact(frames, KEY, B + '-contact.png')
    if 'contact' in sys.argv: sys.exit()
    encode(frames, B + '-x640.gif', 640, int(os.environ.get('MC3', 80)))
    encode(frames, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    encode(frames, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
