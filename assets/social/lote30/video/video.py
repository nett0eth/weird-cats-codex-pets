"""Batch 30 promo: 'YOU'VE SEEN THESE CAT VIDEOS. / NOT LIKE THIS.' Square 1080, 30 fps.
Our text lives OUTSIDE the GIF window (GIFs already carry their own caption + watermark).
Usage: python3 video.py out.mp4 music.wav [--stills t1,t2]"""
import sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from timeline import STARTS, DUR, DROP, BREAK, BOOM, END_T, TOTAL, B
W = H = 1080; FPS = 30
GDIR = '/home/user/lote30/assets/social/lote30/gifs/giphy-1024/'
FONT = 'fonts/PressStart2P-Regular.ttf'
ORDER = ['02_autopilot', '05_so_close', '03_watching_the_chart', '07_let_him_cook', '01_stop_printing',
         '06_wake_up', '04_i_slid', '09_too_much_liquidity', '08_liquidated', '10_blind_mint']
LABEL = {'01_stop_printing': 'THE PRINTER CAT', '02_autopilot': 'THE VACUUM RIDER', '03_watching_the_chart': 'THE TENNIS FAN',
         '04_i_slid': 'THE FLOOR SLIDE', '05_so_close': 'THE BIRD CHATTER', '06_wake_up': 'THE 5 A.M. ALARM',
         '07_let_him_cook': 'MAKING BISCUITS', '08_liquidated': 'THE COUCH FAIL', '09_too_much_liquidity': 'THE FAUCET CAT',
         '10_blind_mint': 'THE BAG HEAD'}
# aura colours (no purple)
AURA = {'01_stop_printing': (255, 60, 60), '02_autopilot': (120, 220, 255), '03_watching_the_chart': (255, 230, 40),
        '04_i_slid': (255, 110, 20), '05_so_close': (150, 255, 60), '06_wake_up': (255, 200, 60), '07_let_him_cook': (40, 140, 255),
        '08_liquidated': (200, 210, 220), '09_too_much_liquidity': (60, 255, 120), '10_blind_mint': (255, 120, 80)}
GOLD = (255, 210, 80); CHAR = np.array([12, 13, 15]); NAVY = np.array([10, 18, 44])
rng = np.random.default_rng(30)

def load_gif(path):
    im = Image.open(path); fr, ts, t = [], [], 0.0
    for i in range(im.n_frames):
        im.seek(i); fr.append(im.convert('RGB')); ts.append(t); t += (im.info.get('duration') or 80) / 1000
    return fr, np.array(ts), t
GIFS = {k: load_gif(GDIR + f'weirdcats_{k}.gif') for k in ORDER}
def fidx(k, t):
    fr, ts, tot = GIFS[k]; return int(np.searchsorted(ts, t % tot, 'right') - 1)
GS = 740
BIG = {k: [f.resize((GS, GS), Image.LANCZOS) for f in GIFS[k][0]] for k in ORDER}
TILE = 220
TILES = {k: [f.resize((TILE, TILE), Image.LANCZOS) for f in GIFS[k][0]] for k in ORDER}

_tc = {}
def text_img(s, size, fill=(255, 255, 255), stroke=None):
    key = (s, size, fill, stroke)
    if key in _tc: return _tc[key]
    f = ImageFont.truetype(FONT, size); st = stroke if stroke is not None else max(4, size // 9)
    bb = f.getbbox(s); w = bb[2] - bb[0] + 2 * st + 8 + size // 8; h = bb[3] - bb[1] + 2 * st + 8 + size // 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    ox, oy = st + 4 - bb[0], st + 4 - bb[1]
    # soft halo
    halo = Image.new('RGBA', (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
    hd.text((ox + size // 12, oy + size // 12), s, font=f, fill=(0, 0, 0, 140), stroke_width=st + 2, stroke_fill=(0, 0, 0, 140))
    im.alpha_composite(halo)
    d.text((ox, oy), s, font=f, fill=fill + (255,), stroke_width=st, stroke_fill=(0, 0, 0, 255))
    _tc[key] = im; return im

def paste_c(c, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 0.01: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.NEAREST)
    if alpha < 0.99:
        im = im.copy(); im.putalpha(Image.fromarray((np.asarray(im.getchannel('A'), np.float32) * alpha).astype(np.uint8)))
    c.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

LOGO = Image.open('logo.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())

# ---- background: charcoal->navy pixel gradient with drifting pixel dust (1/4 res)
S = 4; w4 = W // S
BG = np.zeros((w4, w4, 3), np.uint8)
for y in range(w4): BG[y] = (CHAR * (1 - y / w4) + NAVY * (y / w4) * 1.3).clip(0, 255)
DUST = rng.uniform(0, 1, (70, 4))  # x, y, speed, size
def bg(t, tint=None, pulse=0.0):
    a = BG.astype(np.float32).copy()
    if tint is not None:
        g = np.linspace(0, 1, w4)[:, None, None] ** 1.5
        a += np.array(tint, np.float32)[None, None, :] * g * (0.12 + 0.12 * pulse)
    for x, y, sp, sz in DUST:
        yy = int(((y - t * (0.02 + 0.05 * sp)) % 1) * w4); xx = int((x + 0.01 * math.sin(t + y * 9)) * w4) % w4
        v = 60 + 90 * sp; a[yy, xx] = np.maximum(a[yy, xx], v)
    # scanlines
    a[::2] *= 0.88
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.NEAREST).convert('RGBA')

def ease_back(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def flash(c, a, col=(255, 255, 255)):
    if a > 0.01: c.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * min(a, 1)),)))
def beat_pulse(t):
    if t < DROP: return 0.0
    return math.exp(-((t - DROP) % B) * 9)

def window(c, k, gi, cx, cy, size, col, glow=0.0):
    g = BIG[k][gi]
    if size != GS: g = g.resize((size, size), Image.BILINEAR)
    b = max(5, size // 95); d = ImageDraw.Draw(c)
    x0, y0 = int(cx - size / 2), int(cy - size / 2)
    # glow aura (pixel steps)
    for r in range(4, 0, -1):
        a = int((40 + 60 * glow) / r)
        d.rectangle([x0 - 2 * b - r * 7, y0 - 2 * b - r * 7, x0 + size + 2 * b + r * 7, y0 + size + 2 * b + r * 7], fill=None, outline=col + (a,), width=7)
    d.rectangle([x0 - 2 * b, y0 - 2 * b, x0 + size + 2 * b - 1, y0 + size + 2 * b - 1], fill=col + (255,))
    d.rectangle([x0 - b, y0 - b, x0 + size + b - 1, y0 + size + b - 1], fill=(0, 0, 0, 255))
    c.paste(g, (x0, y0))

def rgb_split(c, amt):
    if amt < 1: return c
    a = np.asarray(c.convert('RGB')).copy(); s = int(amt)
    a[:, s:, 0] = a[:, :-s, 0]; a[:, :-s, 2] = a[:, s:, 2]
    return Image.fromarray(a).convert('RGBA')

GY = 440  # GIF centre
def render(t):
    if t < DROP:  # ---- intro hook
        c = bg(t)
        lines = [("YOU'VE SEEN", 64, (255, 255, 255), 330, 0.0), ('THESE CAT VIDEOS.', 56, (255, 255, 255), 430, 1.0),
                 ('NOT LIKE', 110, GOLD, 640, 2.5), ('THIS.', 110, GOLD, 790, 2.5)]
        for s, sz, col, y, ts in lines:
            u = t - ts
            if u >= 0:
                sh = 18 * math.exp(-u * 10) if ts >= 2.5 else 0
                alpha = 0.35 if (ts < 2.5 and t >= 2.5) else 1.0
                paste_c(c, text_img(s, sz, col), W / 2 + rng.normal(0, sh + 1e-6), y + rng.normal(0, sh + 1e-6), 1 + 0.8 * math.exp(-u * 15), alpha)
        flash(c, 0.4 * math.exp(-t * 9) + (0.6 * math.exp(-(t - 1.0) * 10) * 0.6 if t >= 1.0 else 0) + (0.8 * math.exp(-(t - 2.5) * 9) if t >= 2.5 else 0))
        if t > DROP - 0.25: flash(c, (t - (DROP - 0.25)) / 0.25, (0, 0, 0))
        return c
    if t < BREAK:  # ---- one GIF per cut
        i = max(j for j in range(10) if STARTS[j] <= t + 1e-9); u = t - STARTS[i]; D = DUR[i]; k = ORDER[i]; col = AURA[k]
        p = beat_pulse(t)
        c = bg(t, col, p)
        e = ease_back(u / 0.3)
        sz = int(GS * (0.55 + 0.45 * e) * (1 + 0.012 * p))
        shake = 16 * math.exp(-u * 12)
        gi = fidx(k, u + 0.0)
        window(c, k, gi, W / 2 + rng.normal(0, shake + 1e-6), GY + rng.normal(0, shake + 1e-6), sz, col, p)
        # label band (below the GIF, above X's bottom safe area)
        num = f'{ORDER.index(k) + 1:02d}/10'
        if u > 0.12:
            paste_c(c, text_img(f'VIRAL CLASSIC {num}', 28, col), W / 2, 878, 1 + 0.5 * math.exp(-(u - 0.12) * 16))
        if u > 0.22:
            paste_c(c, text_img(LABEL[k], 44), W / 2, 936, 1 + 0.7 * math.exp(-(u - 0.22) * 16))
        flash(c, 0.6 * math.exp(-u * 12))
        if i == 4: flash(c, 0.5 * math.exp(-u * 4), GOLD)  # key lift
        c = rgb_split(c, 14 * math.exp(-u * 18))
        if u > D - 0.08: flash(c, (u - (D - 0.08)) / 0.08 * 0.5)
        return c
    if t < BOOM:  # ---- breakdown: all ten flash past, then silence
        u = t - BREAK; n = min(9, int(u / 0.25)); k = ORDER[n]; col = AURA[k]
        c = bg(t, col, 0.0)
        if u < 2.5 - 0.3:
            sz = int(GS * (0.75 + 0.03 * (u % 0.25) / 0.25 * 4))
            window(c, k, fidx(k, u * 3), W / 2, GY, sz, col, 1.0)
            paste_c(c, text_img('ALL TEN.', 64, GOLD), W / 2, 920, 1.0)
            flash(c, 0.45 * math.exp(-(u % 0.25) * 20))
        else:
            flash(c, 1.0, (0, 0, 0))
        return c
    if t < END_T:  # ---- grid on the drop
        u = t - BOOM; p = beat_pulse(t)
        c = bg(t, GOLD, p)
        paste_c(c, text_img('10 NEW GIFS', 56), W / 2, 62, 1 + 0.9 * math.exp(-u * 14))
        if u > 0.25: paste_c(c, text_img('ON GIPHY', 56, GOLD), W / 2, 136, 1 + 0.9 * math.exp(-(u - 0.25) * 14))
        rows = [ORDER[0:3], ORDER[3:7], ORDER[7:10]]; idx = 0
        for r, row in enumerate(rows):
            n = len(row); y = 292 + r * 232
            for j, k in enumerate(row):
                x = W / 2 + (j - (n - 1) / 2) * 234
                e = ease_back((u - 0.3 - idx * 0.07) / 0.3)
                if e > 0.05:
                    fr = TILES[k][fidx(k, u)]; s = int(TILE * e * (1 + 0.03 * p))
                    g = fr.resize((s, s), Image.NEAREST) if s != TILE else fr
                    ImageDraw.Draw(c).rectangle([x - s / 2 - 6, y - s / 2 - 6, x + s / 2 + 5, y + s / 2 + 5], fill=AURA[k] + (255,))
                    c.paste(g, (int(x - s / 2), int(y - s / 2)))
                idx += 1
        if u > 1.4: paste_c(c, text_img('SEARCH: WEIRDCATS', 40), W / 2, 935, 1 + 0.6 * math.exp(-(u - 1.4) * 14))
        flash(c, 0.95 * math.exp(-u * 5))
        return c
    u = t - END_T  # ---- end card
    c = bg(t)
    lw = int(860 * (1 + 0.2 * math.exp(-u * 8)))
    lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    c.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(420 - lg.height / 2)))
    if u > 0.5: paste_c(c, text_img('STAY WEIRD.', 56, GOLD), W / 2, 650, 1 + 0.6 * math.exp(-(u - 0.5) * 14))
    if u > 1.0: paste_c(c, text_img('giphy.com/weirdcats', 34), W / 2, 750)
    flash(c, 0.5 * math.exp(-u * 8))
    fade = max(0, (t - (TOTAL - 1.4)) / 1.4)
    if fade > 0: flash(c, fade, (0, 0, 0))
    return c

if __name__ == '__main__':
    out = sys.argv[1]; music = sys.argv[2]
    if '--stills' in sys.argv:
        for ts in sys.argv[sys.argv.index('--stills') + 1].split(','):
            render(float(ts)).convert('RGB').save(f'still_{float(ts):05.2f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', music, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '1600k', '-bufsize', '3200k', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        p.stdin.write(render(f / FPS).convert('RGB').tobytes())
        if f % 300 == 0: print(f, '/', nf, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
