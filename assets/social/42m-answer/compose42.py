# 42M+ GIPHY views GIF "THE ANSWER" (viral 'cats staring at nothing'), made in the cloud, no GPT run.
# Room = GPT-painted living room plate of the 40M GIF with the tree/cats/rug painted out (room42.py).
# Cats = original site atlas pets 08 Spectrum / 14 Nova / 19 Mellow (head turns = atlas look rows 9-10).
# Story: three cats stare at an empty wall, heads track something invisible in perfect sync, freeze, '!'.
# A ghost writes 42M+ on the wall in pale cyan only they can see, it flashes into the gold milestone title
# (42M+ / VIEWS ON GIPHY + logo, confetti, cats hop). Title flips out, the middle cat looks at YOU, then
# everybody goes back to staring at nothing: seamless loop.
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/a/'
src = open(HERE + '/compose33.py', encoding='utf-8').read().split('# ---------------- pets ----------------')[0]
src = src.replace("TITLE = title('33M+', 25)", "F['4'] = ['...##.', '..###.', '.#.##.', '##.##.', '######', '...##.', '...##.']\nF['2'] = ['.####.', '##..##', '....##', '...##.', '..##..', '.##...', '######']\nTITLE = title('42M+', 25)")
g = {'__file__': HERE + '/compose33.py'}; exec(compile(src, 'compose33_head', 'exec'), g)
W, FPS, YEL, GOLD, WHT, TEAL, TITLE, CAPI, MARK, title_flip, NSTRIP, grid = [g[k] for k in 'W FPS YEL GOLD WHT TEAL TITLE CAPI MARK title_flip NSTRIP grid'.split()]
TITLE_Y = g['TITLE_Y']; CAP_Y = g['CAP_Y']; RED = (255, 40, 48); N = 150; GHOST = (150, 235, 255)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
ROOM = Image.open(A + 'room42.png').convert('RGBA')

# ---------------- cats ----------------
S = 1.55; CW, CH = round(192 * S), round(208 * S); FOOT = round(198 * S)
_c = {}
def cell(pid, r, c):
    if (pid, r, c) not in _c:
        a = np.asarray(Image.open(A + f'sheet_{pid}.png').convert('RGBA').crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))).copy()
        a[..., 3] = np.where(a[..., 3] > 110, 255, 0); a[a[..., 3] == 0] = 0
        _c[pid, r, c] = Image.fromarray(a).resize((CW, CH), Image.NEAREST)
    return _c[pid, r, c]
HOME = {'08': (205, 935), '14': (512, 968), '19': (820, 935)}
def look(x, feet, tx, ty):
    dx, dy = tx - x, ty - (feet - 190)
    k = round(((math.atan2(dx, -dy) + 2 * math.pi) % (2 * math.pi)) / (math.pi / 8)) % 16
    return (9 if k < 8 else 10, k % 8)
def lit(sp, x, glow):
    """night shade: cool on the window side, faint cyan spill from the ghost writing"""
    a = np.asarray(sp).astype(np.float32); al = a[..., 3] > 0
    a[..., :3] *= np.array([.90, .93, 1.04])
    if glow > 0:
        yy = np.arange(sp.height)[:, None] / sp.height; r = np.round(np.clip(1 - yy * 1.6, 0, 1) * 4) / 4 * glow
        a[..., 0] += r * 30; a[..., 1] += r * 60; a[..., 2] += r * 80
    a[~al] = 0; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def put_cat(fr, pid, x, feet, rc, z=0, sq=1.0, glow=0, rot=0):
    base = cell(pid, *rc)
    k = max(.35, 1 - z / 260); sh = Image.new('RGBA', (76, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(sh); w = 30 * k
    d.ellipse((38 - w, 8 - 6 * k, 38 + w, 8 + 6 * k), fill=(6, 4, 4, int(110 * k))); d.ellipse((38 - w * .78, 8 - 4 * k, 38 + w * .78, 8 + 4 * k), fill=(6, 4, 4, int(190 * k)))
    sh = sh.resize((76 * 4, 64), Image.NEAREST); fr.alpha_composite(sh, (round(x - 152 + 10), round(feet - 36)))
    sp = lit(base, x, glow); ox, oy = x - CW / 2, feet - z - FOOT
    if sq != 1.0:
        h = round(FOOT * sq); wd = round(CW * (2 - sq) ** .6); sp = sp.crop((0, 0, CW, FOOT)).resize((wd, h), Image.NEAREST); ox, oy = x - wd / 2, feet - z - h
    if rot:
        s2 = sp.rotate(rot, Image.NEAREST, expand=True, center=(sp.width / 2, sp.height * .92)); ox -= (s2.width - sp.width) / 2; oy -= (s2.height - sp.height) / 2; sp = s2
    fr.alpha_composite(sp, (round(ox), round(oy)))

# ---------------- timeline ----------------
TRACK0, TRACK1 = 16, 66      # heads follow the invisible thing
FREEZE = 70; BANG0 = 72       # everybody locks on the same spot, '!'
GH0, GH1 = 84, 104            # ghost writes 42M+ on the wall
FLASH = 106; TOUT = 132; LOOKU = 138  # title out, middle cat looks at the viewer
G = grid('42M+'); U = 25; X0 = W // 2 - G.shape[1] * U // 2; Y0 = TITLE_Y - 7 * U // 2
SPOT0 = (300, 430)
PATH = [(0, SPOT0), (TRACK0, SPOT0), (28, (180, 300)), (36, (420, 210)), (44, (700, 300)), (50, (700, 300)), (58, (560, 520)), (TRACK1, (512, Y0 + 80))]
def spot(t):
    if t <= 0: return SPOT0
    for (a, p), (b, q) in zip(PATH, PATH[1:]):
        if a <= t <= b: k = ease((t - a) / max(1, b - a)); return lerp(p[0], q[0], k), lerp(p[1], q[1], k)
    if t < TOUT + 4: return (512, Y0 + 80)
    k = ease((t - TOUT - 4) / (N - 1 - TOUT - 4)); return lerp(512, SPOT0[0], k), lerp(Y0 + 80, SPOT0[1], k)
def stroke():
    todo = {(x, y) for y, x in zip(*np.nonzero(G))}; out = []; gx = [0, 7, 14, 22, 99]
    for i in range(4):
        cells = {c for c in todo if gx[i] <= c[0] < gx[i + 1]}; cur = min(cells, key=lambda c: (c[1], c[0]))
        while cells:
            out.append(cur); cells.discard(cur)
            if cells: cur = min(cells, key=lambda c: (max(abs(c[0] - cur[0]), abs(c[1] - cur[1])), c[0] + .1 * c[1]))
    return out
ST = stroke()
def nst(t): return max(0, min(len(ST), round(len(ST) * (t - GH0 + 1) / (GH1 - GH0))))

def glow_layer(pts, r, a):
    im = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(im)
    for k in (1.0, .74, .5, .3):
        for (x, y) in pts:
            R = r * k / 4; d.ellipse((x / 4 - R, y / 4 - R, x / 4 + R, y / 4 + R), fill=int(a * (1.15 - k) ** 1.15))
    return im.resize((W, W), Image.NEAREST)
def add(fr, m, col):
    lay = Image.merge('RGB', [m.point(lambda v, c=c: v * c // 255) for c in col]); return ImageChops.add(fr.convert('RGB'), lay).convert('RGBA')
BANG = ['.XXXX.', '.XXXX.', '.XXXX.', '..XX..', '..XX..', '......', '..XX..', '..XX..']
def bang(fr, x, y, k):
    u = 7; h = [3, 9, 8, 7][min(3, k)]; d = ImageDraw.Draw(fr)
    for off, col in ((5, (6, 6, 10)), (0, YEL)):
        for j, r in enumerate(BANG):
            for i, c in enumerate(r):
                if c == 'X': X = x + (i - 3) * u; Y = y + (j - 8) * h; d.rectangle((X - off, Y - off, X + u - 1 + off, Y + h - 1 + off), fill=col)
def spark(fr, x, y, s, col=WHT):
    d = ImageDraw.Draw(fr); u = max(2, int(5 * s))
    for (a, b) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)): d.rectangle((x + a * u - u // 2, y + b * u - u // 2, x + a * u + u // 2, y + b * u + u // 2), fill=col)
rc = random.Random(42)
CCOL = [GOLD, YEL, TEAL, RED, WHT]
CONF = [(rc.uniform(0, W), rc.uniform(-380, 0), rc.choice(CCOL), rc.uniform(33, 42), rc.uniform(-2, 2), rc.choice([(10, 20), (15, 10), (10, 10)])) for _ in range(80)]
def confetti(fr, age):
    d = ImageDraw.Draw(fr)
    for (x, y, c, vy, vx, (w, h)) in CONF:
        yy = y + vy * age; xx = x + vx * age + 14 * math.sin((age + x) / 6)
        if -20 < yy < W:
            if (age + int(x)) % 6 < 3: w, h = h, w
            d.rectangle((xx, yy, xx + w, yy + h), fill=c)
def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
LAG = {'08': 0, '14': 1, '19': 2}   # one frame apart: creepy sync
def cats(fr, t, glow):
    for pid in ('08', '19', '14'):
        hx, hy = HOME[pid]; z, sq = 0, 1.0; tl = t - (LAG[pid] if TRACK0 <= t < FREEZE else 0)
        tx, ty = spot(tl); rcell = look(hx, hy, tx, ty)
        rot = -max(-1, min(1, (tx - hx) / 380)) * 7          # curious lean toward the thing
        if BANG0 - 2 <= t < BANG0 + 3: z = (0, 10, 22, 14, 4)[t - BANG0 + 2]
        if FLASH <= t < TOUT:
            u = (t - FLASH + {'08': 0, '14': 4, '19': 8}[pid]) % 12
            if u < 6: z = (16, 34, 42, 34, 16, 0)[u]
            if u in (0, 6): sq = .9
        if pid == '14' and LOOKU <= t < N - 3: rcell = (0, 0); rot = 0          # looks straight at you
        put_cat(fr, pid, hx, hy, rcell, z, sq, glow, round(rot))
        if BANG0 <= t < BANG0 + 9: bang(fr, hx + 6, round(hy - FOOT - 30 - z), t - BANG0)

rs = random.Random(7)
SPK = [(FLASH + j * 1.6, rs.choice([rs.uniform(30, 120), rs.uniform(905, 990)]), rs.uniform(90, 320)) for j in range(16)]
DUST = [(rs.uniform(0, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)) for _ in range(9)]
def render(t):
    fr = ROOM.copy()
    # the 'nothing': a very faint shimmer only between frames 16 and 66 (barely visible, like dust in moonlight)
    if TRACK0 <= t < FREEZE:
        x, y = spot(t); d = ImageDraw.Draw(fr)
        for (ph, ox, oy) in DUST:
            if (t + int(ph * 7)) % 7 < 2:
                px = round(x + ox * 26); py = round(y + oy * 22); d.rectangle((px, py, px + 3, py + 3), fill=(70, 110, 150))
    n = nst(t) if GH0 <= t < FLASH else 0
    glow = 0
    if GH0 <= t < FLASH:
        pts = [(X0 + c[0] * U + U / 2, Y0 + c[1] * U + U / 2) for c in ST[:n]]
        fr = add(fr, glow_layer(pts[::3], 150, 46), GHOST); glow = .25 * n / len(ST)
        d = ImageDraw.Draw(fr); fl = (t % 3 == 0)
        for i, (x, y) in enumerate(ST[:n]):
            col = WHT if n - i < 4 else (GHOST if not fl or i % 5 else (90, 160, 200))
            d.rectangle((X0 + x * U + 3, Y0 + y * U + 3, X0 + x * U + U - 4, Y0 + y * U + U - 4), fill=col)
    if FLASH <= t < TOUT: fr = add(fr, glow_layer([(300, 190), (512, 190), (720, 190)], 420, 24), (255, 150, 30))
    cats(fr, t, glow)
    if FLASH <= t:
        confetti(fr, t - FLASH)
        if t < TOUT: fr.alpha_composite(TITLE, (W // 2 - TITLE.width // 2, TITLE_Y - TITLE.height // 2 + (0 if t > FLASH + 2 else (-14, 8, -3)[t - FLASH])))
        elif t - TOUT - int((NSTRIP - 1) * .35) < 2: title_flip(fr, t - TOUT, out=True)
        if FLASH + 3 <= t < TOUT + 1: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
        for (s, x, y) in SPK:
            if 0 <= t - s < 8 and t < TOUT: spark(fr, int(x), int(y), [.4, .6, .8, 1, 1, .8, .6, .4][int(t - s)], YEL)
    if 0 <= t - FLASH < 5: fr = roll(fr, [(0, 14), (9, -7), (-7, 4), (4, -2), (0, 0)][t - FLASH])
    zk = 0 if t < LOOKU else ease((t - LOOKU + 1) / 4) if t < N - 4 else ease((N - t - 1) / 3)
    if zk > 0:                                                   # punch in: he sees you
        z = 1 + .55 * zk; cx, cy = lerp(512, HOME['14'][0], zk), lerp(512, HOME['14'][1] - 230, zk); w = W / z
        x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - w / 2), W - w)
        fr = fr.crop((round(x0), round(y0), round(x0 + w), round(y0 + w))).resize((W, W), Image.NEAREST)
    fr.alpha_composite(MARK, (20, 18))
    fl = {FLASH: .7, FLASH + 1: .3, FLASH + 2: .1}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return fr.convert('RGB')

def encode(raw, out, size, mc):
    pal = HERE + '/pal.png'; vf = f'scale={size}:{size}:flags=area,' if size != W else ''
    inp = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{W}', '-framerate', str(FPS), '-i', '-']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-vf', vf + f'palettegen=max_colors={mc}:stats_mode=full', '-frames:v', '1', '-update', '1', pal], input=raw, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-i', pal, '-lavfi', f'[0:v]{vf}null[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out], input=raw, check=True); os.remove(pal)
def contact(fs, path):
    th = [render(f).resize((480, 480), Image.LANCZOS) for f in fs]; cs = Image.new('RGB', (1920, 480 * ((len(th) + 3) // 4)))
    for i, im in enumerate(th): cs.paste(im, ((i % 4) * 480, (i // 4) * 480))
    cs.save(path)
if __name__ == '__main__':
    B = HERE + '/weirdcats-42m-answer'
    if 'contact' in sys.argv: contact([int(x) for x in sys.argv[2].split(',')], B + '-contact.png'); sys.exit()
    raw = b''.join(render(t).tobytes() for t in range(N))
    for tag, sz, mc in (('-x640', 640, 112), ('-x', 720, 112), ('-1024', 1024, 160)):
        encode(raw, B + tag + '.gif', sz, mc); print(tag, round(os.path.getsize(B + tag + '.gif') / 1e6, 2), 'MB')
