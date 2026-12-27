"""'THE LONGEST 10 SECONDS' - promo video for Weird Cats GIF batch 29 (New Year 2027).
Square 1080, 30 fps. Clock 23:59:50 -> 00:00:00, one GIF per second, fireworks at zero, grid + GIPHY CTA.
Usage: python3 video.py out.mp4 music.wav [--stills t1,t2,...]"""
import sys, glob, colorsys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = H = 1080; FPS = 30; TOTAL = 41.0
B = 0.5; SEG = [7, 7, 6, 6, 6, 5, 5, 5, 4, 4]; T0 = 2.5
STARTS = [T0 + sum(SEG[:i]) * B for i in range(10)]
DUR = [s * B for s in SEG]
ZERO = 30.0; GRID_T = 32.5; END_T = 37.0
HERE = '/home/user/v29vid/'
FONT = HERE + 'fonts/PressStart2P-Regular.ttf'
# countdown order: digit 10 -> 1
ORDER = ['01_be_weirder', '06_2027_loaded', '08_no_hats', '03_im_fine', '07_party_animal',
         '04_pop', '10_new_year_same_bags', '05_wake_me_in_2027', '09_new_year_same_weird', '02_happy_new_year']
COLS = [(255, 196, 40), (40, 220, 255), (255, 70, 60), (80, 230, 110), (255, 140, 30),
        (255, 255, 255), (60, 150, 255), (255, 210, 90), (40, 255, 200), (255, 90, 70)]
NAVY = np.array([10, 18, 44]); CHAR = np.array([12, 13, 15])
rng = np.random.default_rng(29)

# ---------- GIF loading
def load_gif(path):
    im = Image.open(path); frames, times, t = [], [], 0.0
    for i in range(im.n_frames):
        im.seek(i); frames.append(im.convert('RGB')); times.append(t); t += (im.info.get('duration') or 80) / 1000
    return frames, np.array(times), t

GIFS = {}
for k in ORDER:
    GIFS[k] = load_gif(glob.glob(HERE + f'gifs/weirdcats_v29_{k}.gif')[0])

def frame_at(k, t):
    fr, ts, tot = GIFS[k]; t = t % tot
    return fr[int(np.searchsorted(ts, t, 'right') - 1)], int(np.searchsorted(ts, t, 'right') - 1)

def best_offset(k, span):
    """start offset whose visible window has the most motion"""
    fr, ts, tot = GIFS[k]
    small = [np.asarray(f.resize((64, 64), Image.BILINEAR), np.int16) for f in fr]
    diffs = [np.abs(small[i] - small[i - 1]).mean() for i in range(len(small))]
    best, bo = -1, 0.0
    for o in np.arange(0, tot, 0.08):
        s = 0
        for i, ti in enumerate(ts):
            dt = (ti - o) % tot
            if dt < span: s += diffs[i]
        if s > best: best, bo = s, o
    return bo

OFFS = {k: best_offset(k, DUR[i] - 0.45) for i, k in enumerate(ORDER)}
print('offsets', {k: round(v, 2) for k, v in OFFS.items()}, flush=True)
TILE = 230
TILES = {k: [f.resize((TILE, TILE), Image.LANCZOS) for f in GIFS[k][0]] for k in ORDER}

# ---------- text
_tc = {}
def text_img(s, size, fill=(255, 255, 255), stroke=None, rainbow=False):
    key = (s, size, fill, stroke, rainbow)
    if key in _tc: return _tc[key]
    f = ImageFont.truetype(FONT, size); st = stroke if stroke is not None else max(4, size // 10)
    bb = f.getbbox(s); w = bb[2] - bb[0] + 2 * st + 8; h = bb[3] - bb[1] + 2 * st + 8
    im = Image.new('RGBA', (w, h + size // 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    ox, oy = st + 4 - bb[0], st + 4 - bb[1]
    # soft shadow
    d.text((ox + size // 10, oy + size // 10), s, font=f, fill=(0, 0, 0, 150), stroke_width=st, stroke_fill=(0, 0, 0, 150))
    if rainbow:
        x = ox
        hues = [0.0, 0.06, 0.13, 0.33, 0.5, 0.58]
        for i, ch in enumerate(s):
            r, g, b = colorsys.hsv_to_rgb(hues[i % len(hues)], 0.85, 1.0)
            d.text((x, oy), ch, font=f, fill=(int(r * 255), int(g * 255), int(b * 255), 255), stroke_width=st, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(ch)
    else:
        d.text((ox, oy), s, font=f, fill=fill + (255,), stroke_width=st, stroke_fill=(0, 0, 0, 255))
    _tc[key] = im; return im

def paste_c(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.NEAREST)
    if alpha < 0.99:
        a = np.asarray(im.getchannel('A'), np.float32) * alpha
        im = im.copy(); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2))) if (
        0 <= int(cx - im.width / 2) and 0 <= int(cy - im.height / 2) and int(cx + im.width / 2) <= W and int(cy + im.height / 2) <= H) \
        else canvas.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

LOGO = Image.open(HERE + 'weird-cats-logo-2026.png').convert('RGBA')
LOGO = LOGO.crop(LOGO.getbbox())

# ---------- background at 1/4 res (pixel look)
S = 4; w4 = W // S
sky = np.zeros((w4, w4, 3), np.uint8)
for y in range(w4):
    k = y / w4
    sky[y] = (CHAR * (1 - k) + NAVY * k * 1.4).clip(0, 255)
# stars
for _ in range(90):
    x, y = rng.integers(0, w4), rng.integers(0, 150)
    sky[y, x] = (200, 210, 230) if rng.random() < .5 else (120, 130, 160)
# skyline
city = sky.copy(); mask_city = np.zeros((w4, w4), bool)
x = 0
while x < w4:
    bw = int(rng.integers(10, 26)); bh = int(rng.integers(20, 70))
    top = w4 - bh; c = np.array([14, 20, 38]) + rng.integers(0, 10)
    city[top:, x:x + bw] = c; mask_city[top:, x:x + bw] = True
    for wy in range(top + 3, w4 - 2, 4):
        for wx in range(x + 2, x + bw - 2, 3):
            if rng.random() < 0.35: city[wy, wx] = (255, 205, 90) if rng.random() < .8 else (120, 220, 255)
    if rng.random() < .3: city[top - 6:top, x + bw // 2] = c  # antenna
    x += bw + int(rng.integers(0, 3))
BG = city

# ---------- fireworks
bursts = []  # (t, x, y, col, n, speed)
def burst(t, x=None, y=None, col=None, n=70, sp=40):
    bursts.append((t, x if x is not None else rng.uniform(30, w4 - 30), y if y is not None else rng.uniform(25, 120),
                   col if col is not None else COLS[rng.integers(0, len(COLS))], n, sp, rng.uniform(0, 6.28)))
for i, st in enumerate(STARTS):
    burst(st, col=COLS[i], n=60, sp=48)
    for b in range(1, SEG[i]):
        if rng.random() < 0.6: burst(st + b * B + rng.uniform(-.1, .1), n=30, sp=30)
for b in range(5): burst(b * B, n=22, sp=22)
for k in range(40): burst(ZERO + k * 0.12 + rng.uniform(0, .1), n=50, sp=rng.uniform(35, 60))
for k in range(int((TOTAL - GRID_T) / 0.6)): burst(GRID_T + k * 0.6, n=28, sp=26)

def draw_fireworks(arr, t):
    for (bt, bx, by, col, n, sp, ph) in bursts:
        dt = t - bt
        if dt < 0 or dt > 1.8: continue
        life = 1 - dt / 1.8
        ang = ph + np.arange(n) * 2 * np.pi / n
        rf = np.random.default_rng(int(bt * 1000) + n).uniform(0.4, 1.0, n)
        r = sp * (1 - np.exp(-dt * 3.2))
        for trail in (0, 0.05, 0.1):
            d2 = max(0, dt - trail); r2 = sp * (1 - np.exp(-d2 * 3.2))
            xs = (bx + np.cos(ang) * r2 * rf).astype(int); ys = (by + np.sin(ang) * r2 * rf + 14 * d2 * d2).astype(int)
            k = life * (1 - trail * 6)
            ok = (xs >= 0) & (xs < w4) & (ys >= 0) & (ys < w4)
            c = (np.array(col) * k).astype(np.uint8)
            arr[ys[ok], xs[ok]] = np.maximum(arr[ys[ok], xs[ok]], c)
            if trail == 0:
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = xs + ddx, ys + ddy; o2 = (x2 >= 0) & (x2 < w4) & (y2 >= 0) & (y2 < w4)
                    arr[y2[o2], x2[o2]] = np.maximum(arr[y2[o2], x2[o2]], (np.array(col) * k * 0.45).astype(np.uint8))
        if dt < 0.12:  # core flash
            yy, xx = int(by), int(bx)
            arr[max(0, yy - 2):yy + 3, max(0, xx - 2):xx + 3] = 255

def bg_frame(t, dim=1.0):
    a = BG.copy()
    draw_fireworks(a, t)
    a[mask_city] = BG[mask_city]  # buildings in front
    if dim < 1: a = (a * dim).astype(np.uint8)
    return Image.fromarray(a).resize((W, H), Image.NEAREST).convert('RGBA')

# ---------- helpers
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def flash(canvas, a, col=(255, 255, 255)):
    if a <= 0.01: return
    ov = Image.new('RGBA', (W, H), col + (int(255 * min(a, 1)),)); canvas.alpha_composite(ov)

def window(canvas, k, t_gif, cx, cy, size, col):
    fr, _ = frame_at(k, t_gif)
    g = fr.resize((size, size), Image.LANCZOS if size >= 300 else Image.BILINEAR)
    b = max(6, size // 100)
    sh = Image.new('RGBA', (size + 4 * b, size + 4 * b), (0, 0, 0, 120))
    canvas.alpha_composite(sh, (int(cx - size / 2 - 2 * b + 14), int(cy - size / 2 - 2 * b + 18))) if cx - size / 2 > 40 else None
    d = ImageDraw.Draw(canvas)
    x0, y0 = int(cx - size / 2), int(cy - size / 2)
    d.rectangle([x0 - 2 * b, y0 - 2 * b, x0 + size + 2 * b - 1, y0 + size + 2 * b - 1], fill=col + (255,))
    d.rectangle([x0 - b, y0 - b, x0 + size + b - 1, y0 + size + b - 1], fill=(0, 0, 0, 255))
    canvas.paste(g, (x0, y0))

def clock(canvas, s, y=58, size=48, col=(255, 210, 80)):
    paste_c(canvas, text_img(s, size, col), W / 2, y)

def fuse(canvas, t):
    p = min(max((t) / ZERO, 0), 1)
    d = ImageDraw.Draw(canvas)
    x1 = int(60 + (W - 120) * (1 - p)); y = 1040
    for x in range(60, x1, 8):
        d.rectangle([x, y - 4 if (x // 8) % 2 else y - 2, x + 7, y + 3], fill=(200, 170, 120, 255))
    # spark
    for _ in range(10):
        dx, dy = rng.normal(0, 10, 2)
        c = COLS[rng.integers(0, 6)]
        d.rectangle([x1 + dx - 3, y + dy - 3, x1 + dx + 3, y + dy + 3], fill=c + (255,))
    d.rectangle([x1 - 6, y - 6, x1 + 6, y + 6], fill=(255, 255, 220, 255))

# ---------- frame
def render(t):
    if t < ZERO:
        c = bg_frame(t, 0.85)
        if t < T0:  # intro
            l1 = text_img('2026 HAS', 88); l2 = text_img('10 SECONDS', 88); l3 = text_img('LEFT.', 88, (255, 210, 80))
            for i, (im, y, ts) in enumerate([(l1, 380, 0.0), (l2, 520, 1.0), (l3, 660, 1.5)]):
                u = t - ts
                if u >= 0:
                    sc = 1 + 1.2 * math.exp(-u * 16)
                    jx = rng.normal(0, 14 * math.exp(-u * 10))
                    paste_c(c, im, W / 2 + jx, y, sc)
            clock(c, '23:59:49')
            flash(c, 0.5 * math.exp(-t * 8) + 0.35 * math.exp(-max(t - 1.0, 0) * 10) * (t >= 1.0) + 0.35 * math.exp(-max(t - 1.5, 0) * 10) * (t >= 1.5))
        else:
            i = max(j for j in range(10) if STARTS[j] <= t); u = t - STARTS[i]; D = DUR[i]; k = ORDER[i]; n = 10 - i
            col = COLS[i]
            # big digit
            if u < 0.75:
                sc = 1 + 0.9 * math.exp(-u * 14)
                sh = 22 * math.exp(-u * 9)
                paste_c(c, text_img(str(n), 520 if n < 10 else 400, (255, 255, 255), stroke=28), W / 2 + rng.normal(0, sh), 560 + rng.normal(0, sh), sc)
            # GIF window
            if u >= 0.45:
                e = ease_back((u - 0.45) / 0.28)
                if u > D - 0.14: e *= max(0.0, 1 - ((u - (D - 0.14)) / 0.14) ** 2 * 0.9)
                size = int(800 * e)
                if size > 20: window(c, k, OFFS[k] + (u - 0.45), W / 2, 575, size, col)
            clock(c, f'23:59:{60 - n:02d}', col=(255, 210, 80))
            flash(c, 0.55 * math.exp(-u * 11))
        fuse(c, t)
        return c
    u = t - ZERO
    if t < GRID_T:  # zero: 2027
        c = bg_frame(t, 1.0)
        flash(c, 0.95 * math.exp(-u * 4))
        sh = 30 * math.exp(-u * 5)
        clock(c, '00:00:00', y=150, size=72, col=(255, 255, 255))
        paste_c(c, text_img('2027', 240, (255, 210, 80), stroke=20), W / 2 + rng.normal(0, sh), 500 + rng.normal(0, sh), 1 + 1.5 * math.exp(-u * 9))
        if u > 0.5:
            paste_c(c, text_img('HAPPY NEW YEAR', 56, rainbow=True), W / 2, 760, 1 + 1.0 * math.exp(-(u - 0.5) * 14))
        return c
    if t < END_T:  # grid
        u = t - GRID_T
        c = bg_frame(t, 0.6)
        paste_c(c, text_img('10 NEW GIFS', 64), W / 2, 72, 1 + 0.8 * math.exp(-u * 14))
        if u > 0.25: paste_c(c, text_img('ON GIPHY', 64, (255, 210, 80)), W / 2, 158, 1 + 0.8 * math.exp(-(u - 0.25) * 14))
        rows = [ORDER[0:3], ORDER[3:7], ORDER[7:10]]
        idx = 0
        for r, row in enumerate(rows):
            n = len(row); y = 330 + r * 248
            for j, k in enumerate(row):
                x = W / 2 + (j - (n - 1) / 2) * 246
                ui = u - 0.35 - idx * 0.08
                e = ease_back(ui / 0.3)
                if e > 0.05:
                    fr = TILES[k][frame_at(k, u + OFFS[k])[1]]
                    s = int(TILE * e)
                    g = fr.resize((s, s), Image.NEAREST) if s != TILE else fr
                    ImageDraw.Draw(c).rectangle([x - s / 2 - 5, y - s / 2 - 5, x + s / 2 + 4, y + s / 2 + 4], fill=COLS[ORDER.index(k)] + (255,))
                    c.paste(g, (int(x - s / 2), int(y - s / 2)))
                idx += 1
        if u > 1.4:
            paste_c(c, text_img('SEARCH: WEIRDCATS', 40), W / 2, 1010, 1 + 0.6 * math.exp(-(u - 1.4) * 14))
        flash(c, 0.6 * math.exp(-u * 10))
        return c
    u = t - END_T  # end card
    c = bg_frame(t, 0.55)
    lw = int(900 * (1 + 0.25 * math.exp(-u * 10)))
    lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    c.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(430 - lg.height / 2)))
    if u > 0.4: paste_c(c, text_img('HAPPY WEIRD YEAR', 48, (255, 210, 80)), W / 2, 640)
    if u > 0.8: paste_c(c, text_img('giphy.com/weirdcats', 32), W / 2, 730)
    flash(c, 0.5 * math.exp(-u * 10))
    fade = max(0, (t - (TOTAL - 1.0)) / 1.0)
    if fade > 0: flash(c, fade, (0, 0, 0))
    return c

if __name__ == '__main__':
    out = sys.argv[1]; music = sys.argv[2]
    if '--stills' in sys.argv:
        for ts in sys.argv[sys.argv.index('--stills') + 1].split(','):
            render(float(ts)).convert('RGB').save(f'{HERE}still_{float(ts):05.2f}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', music, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        p.stdin.write(render(f / FPS).convert('RGB').tobytes())
        if f % 150 == 0: print(f, '/', nf, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
