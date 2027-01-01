# 46M+ GIPHY views SPECIAL GIF "TREADMILL" (viral cat-on-a-treadmill; channel jumped 42M -> 46M+).
# All scene + cat art is GPT-6.3 Astra (canon lock: canon 3 runs, canon 1 presses SPEED +, RGB aura): 5 keyframes in
# ../keyframes/. Code only holds the poses, whole-frame bumps, LED counter 42 -> 46 on the blank console screen, belt
# stripes, flashes, glow, sparkles, confetti, the milestone title 46M+ + VIEWS ON GIPHY and the site logo.
# It never draws or warps a cat.
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KF = HERE + '/../keyframes/'
src = open(HERE + '/compose33.py', encoding='utf-8').read().split('# ---------------- pets ----------------')[0]
src = src.replace("TITLE = title('33M+', 25)",
    "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\n"
    "F['2'] = ['.####.', '##..##', '....##', '...##.', '..##..', '.##...', '######']\n"
    "F['5'] = ['######', '##....', '#####.', '....##', '....##', '##..##', '.####.']\n"
    "TITLE = title('46M+', 25)")
g = {'__file__': HERE + '/compose33.py'}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, RED, TEAL = g['W'], g['FPS'], g['YEL'], g['GOLD'], g['WHT'], g['RED'], g['TEAL']
TITLE, CAPI, MARK, title_flip, NSTRIP, glyphs = g['TITLE'], g['CAPI'], g['MARK'], g['title_flip'], g['NSTRIP'], g['glyphs']
TITLE_Y = 44 + TITLE.height // 2; CAP_Y = TITLE_Y + TITLE.height // 2 + CAPI.height // 2 - 30
N = 150; GRN = (12, 180, 4)
SCR = (124, 600, 313, 639)                      # blank LED screen on the GPT console (same in all 5 KF)
LED = (90, 255, 140); LED_HOT = (255, 90, 70)
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(4 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
        d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
rc = random.Random(4646)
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
SEQ = [(1, 26), (2, 24), (3, 26), (4, 20), (5, 54)]
START = {}; t0 = 0
for k, n in SEQ: START[k] = t0; t0 += n
assert t0 == N
def art(t):
    for k, n in SEQ:
        if START[k] <= t < START[k] + n: return k
# counter: 42 while walking, each SPEED + press jumps it, 43-44-45 blur by, lands on 46
PRESS = [18, START[2] + 10, START[3] + 2, START[3] + 12]
def count(t):
    if t < PRESS[0]: return '42', LED
    if t < START[2]: return '43', LED
    if t < PRESS[1]: return '44', LED
    if t < PRESS[2]: return '45', LED_HOT
    return '46', LED_HOT if t < START[5] else GOLD
DIG = {}
def led_digits(txt, col):
    key = (txt, col)
    if key not in DIG:
        gl = glyphs(txt, 4, col); gw = Image.new('RGBA', gl.size, (0, 0, 0, 0)); gw.putalpha(gl.getchannel('A'))
        halo = Image.new('RGBA', (gl.width + 24, gl.height + 24), (0, 0, 0, 0))
        tint = Image.new('RGBA', gl.size, col + (150,)); tint.putalpha(gl.getchannel('A').point(lambda v: v * 150 // 255))
        halo.alpha_composite(tint, (12, 12)); halo = halo.filter(ImageFilter.GaussianBlur(5)); halo.alpha_composite(gl, (12, 12))
        DIG[key] = halo
    return DIG[key]
def led(fr, t):
    txt, col = count(t)
    x0, y0, x1, y1 = SCR
    if t >= START[5] and (t - START[5]) % 8 < 4: col = WHT                          # final 46 blinks gold/white
    if START[3] <= t < START[4] and t % 4 < 2: col = WHT                          # overheating flicker
    im = led_digits(txt + ('M' if t >= START[5] else ''), col)
    d = ImageDraw.Draw(fr); d.rectangle((x0, y0, x1, y1), fill=(8, 22, 14))
    for y in range(y0 + 2, y1, 4): d.line((x0, y, x1, y), fill=(12, 30, 20))   # scanlines
    fr.alpha_composite(im, ((x0 + x1) // 2 - im.width // 2, (y0 + y1) // 2 - im.height // 2))
BELT = (176, 800, 776)                           # belt top stripes: x0, y, x1
def belt_speed(t):
    if t < PRESS[0]: return 4
    if t < START[2]: return 9
    if t < PRESS[1]: return 16
    if t < START[3]: return 24
    if t < START[4]: return 40
    if t < START[5]: return 22
    return 0
POS = np.cumsum([0] + [belt_speed(t) for t in range(N)])
def belt(fr, t):
    if belt_speed(t) == 0: return
    d = ImageDraw.Draw(fr); x0, y, x1 = BELT; off = POS[t] % 64; ln = 18 + belt_speed(t)
    for x in range(int(x1 + 64 - off), x0, -64):                                 # belt runs right -> left under the cat
        a, b = max(x0, x - ln), min(x1, x)
        if a < b: d.rectangle((a, y + 2, b, y + 6), fill=(150, 158, 172) if belt_speed(t) < 30 else (190, 196, 210))
BTN = (287, 561)
def press_fx(fr, t):
    for p in PRESS:
        a = t - p
        if 0 <= a < 5:
            fr.alpha_composite(glow(*BTN, 60 - a * 8, 1.3, RED))
            for i, (dx, dy) in enumerate(((-34, -28), (0, -42), (34, -28))):
                spark(fr, BTN[0] + dx * (1 + a * .15), BTN[1] + dy * (1 + a * .15), [.5, .8, .6, .4, .3][a], YEL)
TITLE0 = START[5] + 4; TITLE_DONE = TITLE0 + int((NSTRIP - 1) * .35) + 2; TITLE_OUT = N - 10
rs = random.Random(4606)
SPK_T = [dict(s=TITLE_DONE + j * 1.9, x=rs.choice([rs.uniform(30, 110), rs.uniform(915, 990)]), y=rs.uniform(90, 300)) for j in range(12)]
PILE = (900, 820)
def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr
def render(t):
    k = art(t); fr = IM[k].copy(); sh = (0, 0)
    belt(fr, t); led(fr, t); press_fx(fr, t)
    if k == 1: sh = ((0, 0), (0, 2))[(t // 4) % 2]                                 # easy walk bob
    if k == 2: sh = ((0, 0), (-2, 2), (0, 3), (2, 1))[(t // 2) % 4]                # gallop
    if k == 3: sh = ((4, 0), (-4, 3), (5, -2), (-3, 2))[t % 4]                     # way too fast: everything rattles
    if k == 4: sh = ((0, 0), (0, -3), (0, -5), (0, -3))[(t // 2) % 4]              # airborne
    for s, seq in ((START[2], ((0, 8), (4, -3), (-2, 1), (0, 0))), (START[3], ((10, 6), (-8, -4), (6, 3), (-3, -1), (1, 0), (0, 0)))):
        if 0 <= t - s < len(seq): sh = seq[t - s]
    END = START[5]
    if 0 <= t - END < 6: sh = ((0, 14), (8, -6), (-6, 4), (4, -2), (-2, 1), (0, 0))[t - END]   # thud on the gold pile
    fr = roll(fr, sh)
    if k == 5:
        age = t - END; fr.alpha_composite(glow(*PILE, 210 + 16 * math.sin(age / 2), 1))
        for i in range(8):
            ph = (age + i * 3) % 10
            sx = PILE[0] + (-170, 90, -210, 100, -130, 60, -240, 80)[i]; sy = PILE[1] + (-230, -220, -110, -100, -20, -300, -160, -150)[i]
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
    fl = {START[3]: .25, START[4]: .2, END: .6, END + 1: .28, END + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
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
KEY = [5, 20, 30, 44, 52, 62, 70, 80, 97, 110, 125, 145]
if __name__ == '__main__':
    O = HERE + '/..'; B = O + '/weirdcats-46m-treadmill'
    frames = [render(t) for t in range(N)]
    contact(frames, KEY, B + '-contact.png')
    if 'contact' in sys.argv: sys.exit()
    encode(frames, B + '-x640.gif', 640, 80); encode(frames, B + '-x.gif', 720, 96); encode(frames, B + '-1024.gif', 1024, 128)
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
