import json, subprocess, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = H = 1080; FPS = 30
m = json.load(open('/tmp/vid/meta.json')); NREC = m['frames']
INTRO, OUTRO = 3.0, 4.6
F_ANTON = '/tmp/fonts/anton.ttf'; F_SILK = '/tmp/fonts/silk.ttf'
logo = Image.open('/tmp/vid/logo.png').convert('RGBA'); lw = 270; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
def logo_layer(back=True):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x, y = 26, 22
    if back: d.rounded_rectangle((x - 14, y - 10, x + lw + 14, y + logo.height + 10), 14, fill=(12, 13, 15, 255))
    L.alpha_composite(logo, (x, y)); return L
LOGO_REC, LOGO_CARD = logo_layer(True), logo_layer(False)
_cache = {}
def text_img(txt, size, fill=(255, 255, 255), font=F_ANTON, stroke=7):
    k = (txt, size, fill, font)
    if k in _cache: return _cache[k]
    f = ImageFont.truetype(font, size); bb = f.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(t).text((30 - bb[0], 30 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    halo = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(halo).text((30 - bb[0], 30 - bb[1]), txt, font=f, fill=(0, 0, 0, 150), stroke_width=stroke + 8, stroke_fill=(0, 0, 0, 150))
    halo = halo.resize((w // 4, h // 4)).filter(ImageFilter.GaussianBlur(3)).resize((w, h))
    halo.alpha_composite(t); _cache[k] = halo; return halo
def slam(base, txt, size, cx, cy, age, fill=(255, 255, 255), font=F_ANTON, dur=None):
    if age < 0 or (dur is not None and age > dur): return
    t = text_img(txt, size, fill, font)
    s = 1 + 0.55 * max(0, 1 - age / 0.16) ** 2
    a = 1.0
    if dur is not None and age > dur - 0.2: a = max(0, (dur - age) / 0.2)
    if s != 1: t = t.resize((round(t.width * s), round(t.height * s)), Image.BILINEAR)
    sh = 0
    if age < 0.25: sh = round(math.sin(age * 90) * 10 * (1 - age / 0.25))
    if a < 1: t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(t, (round(cx - t.width / 2 + sh), round(cy - t.height / 2)))
def sprite(name, scale):
    im = Image.open(f'/tmp/vid/spr_{name}.png').convert('RGBA'); return im.resize((im.width * scale, im.height * scale), Image.NEAREST)
BG = (12, 13, 15, 255)
big = sprite('beanie', 5)
cats = [sprite(s, 2) for s in ['beanie', 'rusty', 'lucky', 'tux', 'stereo', 'hypno', 'glitch']]
def intro(t):
    im = Image.new('RGBA', (W, H), BG)
    bob = round(math.sin(t * 5) * 4)
    im.alpha_composite(big, (W // 2 - 56 * 5, 600 - 82 * 5 + 120 + bob))
    slam(im, 'YOUR CURSOR', 150, W / 2, 250, t - 0.15)
    slam(im, 'GOT ADOPTED.', 150, W / 2, 400, t - 1.25, fill=(255, 63, 164))
    im.alpha_composite(LOGO_CARD); return im
def outro(t):
    im = Image.new('RGBA', (W, H), BG)
    n = len(cats); span = 150
    for i, c in enumerate(cats):
        ap = t - 0.12 * i
        if ap < 0: continue
        dy = round(max(0, 1 - ap / 0.25) * -60)
        im.alpha_composite(c, (round(W / 2 + (i - (n - 1) / 2) * span - 56 * 2), 420 - 82 * 2 + dy + 40))
    slam(im, 'WEIRD CURSOR', 150, W / 2, 640, t - 0.9)
    slam(im, '7 CATS. 16 MOVES. 0 PRODUCTIVITY.', 46, W / 2, 770, t - 1.6, fill=(255, 225, 74))
    if t > 2.2:
        bl = logo.resize((lw * 2, logo.height * 2), Image.NEAREST); a = min(1, (t - 2.2) / 0.3)
        bl = bl.copy(); bl.putalpha(bl.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(bl, (W // 2 - bl.width // 2, 880))
    im.alpha_composite(LOGO_CARD)
    if t > OUTRO - 0.7:
        k = (t - (OUTRO - 0.7)) / 0.7; ov = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * min(1, k)))); im.alpha_composite(ov)
    return im
caps = m['cap']
for a, b in zip(caps, caps[1:]):
    a['dur'] = min(a['dur'], b['t'] - a['t'] - 0.03)
def rec(i):
    t = i / FPS
    im = Image.open(f'/tmp/vid/fr/{i:05d}.jpg').convert('RGBA')
    im.alpha_composite(LOGO_REC)
    for c in caps:
        age = t - c['t']
        if 0 <= age <= c['dur']:
            slam(im, c['text'], 92, W / 2, 205, age, dur=c['dur'])
            if c.get('sub'): slam(im, c['sub'], 52, W / 2, 300, age - 0.35, fill=(255, 225, 74), dur=c['dur'] - 0.35)
    return im
total = int(INTRO * FPS) + NREC + int(OUTRO * FPS)
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '/tmp/vid/video_noaudio.mp4'], stdin=subprocess.PIPE)
for k in range(total):
    if k == 0: im = intro(2.9)
    elif k < INTRO * FPS: im = intro(k / FPS)
    elif k < INTRO * FPS + NREC: im = rec(k - int(INTRO * FPS))
    else: im = outro((k - int(INTRO * FPS) - NREC) / FPS)
    ff.stdin.write(im.convert('RGB').tobytes())
ff.stdin.close(); ff.wait()
json.dump({'total': total / FPS, 'intro': INTRO, 'nrec': NREC / FPS}, open('/tmp/vid/tl.json', 'w'))
print('done', total / FPS)
