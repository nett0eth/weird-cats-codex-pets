# "THEY LOOK BACK / THE DISTRICT IS WATCHING" - cursor-follow promo (code-made, real reveal strips)
import math, json, sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
BPM = 140; B = 60 / BPM
END_BEAT = 68; TAIL = 1.8
DUR = END_BEAT * B + TAIL
NF = int(DUR * FPS)
A = '/home/user/cv/a/reveal-1011/'
IDX = json.load(open('/home/user/cv/idx.json'))
FONT = '/home/user/cv/f/ps2p.ttf'
CHAR = (12, 13, 15)

def bgcol(i): h = IDX[str(i)]['bg']; return tuple(int(h[k:k+2], 16) for k in (0, 2, 4))

# ---------- sprites ----------
_raw = {}
def strip(i):
    if i not in _raw:
        s = Image.open(A + f'strips/{i}.png').convert('RGBA')
        _raw[i] = [s.crop((k*200, 0, k*200+200, 200)) for k in range(9)]
    return _raw[i]
_sc = {}
def frame(i, k, px):
    key = (i, k, px)
    if key not in _sc:
        f = strip(i)[k]
        if px == 200: im = f
        elif px % 200 == 0 or px == 100: im = f.resize((px, px), Image.NEAREST)
        else: im = f.resize((px, px), Image.BOX)
        _sc[key] = im
    return _sc[key]
HX, HY = 0.4994, 0.5687  # head centre in tile

def look(state, hx, hy, cx, cy, dead):
    """state: dict key->current frame; returns frame index (F,U,UR,R,DR,D,DL,L,UL)"""
    dx, dy = cx - hx, cy - hy; d = math.hypot(dx, dy)
    cur = state
    if d < dead: return 0
    a = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
    nf = 1 + round(a / 45) % 8
    if cur > 0:
        c = (cur - 1) * 45; off = abs(((a - c + 540) % 360) - 180)
        return nf if off >= 30 else cur
    return nf

# ---------- cursor / finger ----------
CUR = ["1","11","121","1221","12221","122221","1222221","12222221","122222221","1222222221","12222211111","1221221","121 1221","11  1221","1    1221","     1221","      11"]
FING = ["     11","    1221","    1221","    1221","    1221","    122111","    12212211","  11122122122111","  12212212212211","  1221222222221","   12222222221","   1222222221","    122222221","    12222221","     1222221","     1111111"]
def pix_sprite(rows, s):
    w = max(len(r) for r in rows); im = Image.new('RGBA', (w*s, len(rows)*s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in '12':
                d.rectangle([c*s, r*s, c*s+s-1, r*s+s-1], fill=(0, 0, 0, 255) if ch == '1' else (255, 255, 255, 255))
    return im
_cur = {}
def cursor(fr, x, y, s=5, finger=False):
    key = (s, finger)
    if key not in _cur:
        sp = pix_sprite(FING if finger else CUR, s)
        glow = Image.new('RGBA', (sp.width+60, sp.height+60), (0, 0, 0, 0))
        a = Image.new('L', glow.size, 0); a.paste(sp.getchannel('A'), (30, 30))
        a = a.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v*0.55))
        g = Image.new('RGBA', glow.size, (255, 255, 255, 255)); g.putalpha(a)
        g.alpha_composite(sp, (30, 30)); _cur[key] = g
    sp = _cur[key]
    ox = 30 + (6*s if finger else 0)
    fr.alpha_composite(sp, (int(x) - ox, int(y) - 30)) if -200 < x < W+200 and -200 < y < H+200 else None

# ---------- text ----------
_txt = {}
def text_img(s, size, col=(255, 255, 255)):
    key = (s, size, col)
    if key in _txt: return _txt[key]
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(s); pad = 40
    im = Image.new('L', (r - l + pad*2, b - t + pad*2), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=255)
    ol = im.filter(ImageFilter.MaxFilter(max(5, size//8*2+1)))
    halo = ol.resize((ol.width//4, ol.height//4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize(ol.size, Image.BILINEAR)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    hl = Image.new('RGBA', im.size, (0, 0, 0, 255)); hl.putalpha(halo.point(lambda v: int(v*0.55))); out.alpha_composite(hl)
    o = Image.new('RGBA', im.size, (0, 0, 0, 255)); o.putalpha(ol); out.alpha_composite(o)
    c = Image.new('RGBA', im.size, col + (255,)); c.putalpha(im); out.alpha_composite(c)
    _txt[key] = out; return out

def slam(fr, s, size, cx, cy, t_local, col=(255, 255, 255), dur=None):
    """slam-in text centred at cx,cy; t_local seconds since start"""
    if t_local < 0 or (dur is not None and t_local > dur): return
    im = text_img(s, size, col)
    k = t_local * FPS
    sc = 1.0 + 0.7 * max(0, 1 - k/5)**2
    alpha = min(1, (k + 1) / 3)
    if dur is not None and dur - t_local < 0.12: alpha *= max(0, (dur - t_local) / 0.12)
    if sc != 1.0: im = im.resize((int(im.width*sc), int(im.height*sc)), Image.NEAREST)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v*alpha)))
    jx = int(random.Random(int(k)).randint(-4, 4)) if k < 6 else 0
    fr.alpha_composite(im, (int(cx - im.width/2) + jx, int(cy - im.height/2)))

# ---------- logo ----------
LOGO = Image.open('/home/user/cv/a/logo.png').convert('RGBA')
_lg = {}
def logo(w):
    if w not in _lg:
        h = round(LOGO.height * w / LOGO.width); l = LOGO.resize((w, h), Image.LANCZOS)
        a = l.getchannel('A').point(lambda v: 255 if v > 100 else 0); l.putalpha(a)
        ol = a.filter(ImageFilter.MaxFilter(5)); o = Image.new('RGBA', l.size, CHAR + (255,)); o.putalpha(ol)
        o.alpha_composite(l); _lg[w] = o
    return _lg[w]
def watermark(fr): fr.alpha_composite(logo(330), (36, 30))

# ---------- path helpers ----------
def cr(p0, p1, p2, p3, t):
    return tuple(0.5*((2*p1[i]) + (-p0[i]+p2[i])*t + (2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*t*t + (-p0[i]+3*p1[i]-3*p2[i]+p3[i])*t**3) for i in range(2))
def path(pts, u):
    u = min(max(u, 0), 1); P = [pts[0]] + pts + [pts[-1]]; seg = len(pts) - 1
    s = min(int(u*seg), seg-1); t = u*seg - s
    return cr(P[s], P[s+1], P[s+2], P[s+3], t)
def ease(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def lerp(a, b, t): return a + (b - a) * t

# ---------- cast ----------
POOL = [i for i in range(29, 361) if not IDX[str(i)]['bad']]
HEROES = [79, 50, 108, 332, 126, 235, 273, 196, 45]
END4 = [79, 108, 273, 50]

# ---------- facade (the District) ----------
FW_COLS, FW_ROWS, PITCH_X, PITCH_Y, WIN = 8, 5, 262, 262, 200
FAC_W = FW_COLS*PITCH_X + 80; FAC_H = FW_ROWS*PITCH_Y + 120
rnd = random.Random(11)
FAC_IDS = rnd.sample(POOL, FW_COLS*FW_ROWS)
def facade_base():
    im = Image.new('RGBA', (FAC_W, FAC_H), (20, 30, 48, 255)); d = ImageDraw.Draw(im)
    r = random.Random(5)
    for y in range(0, FAC_H, 24):  # pixel bricks
        off = 0 if (y//24) % 2 == 0 else 32
        for x in range(-off, FAC_W, 64):
            c = 20 + r.randint(-3, 3); d.rectangle([x+2, y+2, x+61, y+21], fill=(c, c+10, c+28, 255))
    return im
FAC = facade_base()
def win_xy(k):  # top-left of window k in facade coords
    c, r = k % FW_COLS, k // FW_COLS
    return 60 + c*PITCH_X, 70 + r*PITCH_Y
ON_ORDER = list(range(len(FAC_IDS))); random.Random(3).shuffle(ON_ORDER)
def draw_facade(fr, ox, oy, t_on, curxy, states, lit_all=False, tglob=0):
    fr.alpha_composite(FAC.crop((ox, oy, ox+W, oy+H)))
    d = ImageDraw.Draw(fr)
    for k, tid in enumerate(FAC_IDS):
        x, y = win_xy(k); x -= ox; y -= oy
        if x > W or y > H or x + WIN < 0 or y + WIN < 0: continue
        on = lit_all or (t_on is not None and ON_ORDER.index(k) < t_on)
        bg = bgcol(tid)
        d.rectangle([x-14, y-14, x+WIN+13, y+WIN+13], fill=(8, 12, 22, 255))
        d.rectangle([x-20, y+WIN+10, x+WIN+19, y+WIN+22], fill=(46, 60, 88, 255))  # sill
        tile = Image.new('RGBA', (WIN, WIN), bg + (255,))
        kf = 0
        if curxy is not None:
            hx, hy = x + WIN*HX, y + WIN*HY
            kf = look(states.get(k, 0), hx, hy, curxy[0], curxy[1], 40); states[k] = kf
        tile.alpha_composite(frame(tid, kf, WIN))
        if not on:
            tile = Image.blend(Image.new('RGBA', (WIN, WIN), (6, 9, 16, 255)), tile, 0.22)
        fr.alpha_composite(tile, (x, y))
        # window cross bars
        d.rectangle([x, y+WIN//2-3, x+WIN-1, y+WIN//2+2], fill=(8, 12, 22, 120)) if not on else None

# ---------- scene renderers ----------
def tb(b): return b * B   # beat -> seconds

STATE = {}
def st(name): return STATE.setdefault(name, {})

def scene_tile(fr, tid, px, x, y, curxy, key, dead=None):
    s = st(key)
    hx, hy = x + px*HX, y + px*HY
    kf = 0 if curxy is None else look(s.get('k', 0), hx, hy, curxy[0], curxy[1], dead or px*0.09)
    s['k'] = kf
    fr.alpha_composite(frame(tid, kf, px), (int(x), int(y)))

def render(fi):
    t = fi / FPS; bt = t / B
    fr = Image.new('RGBA', (W, H), CHAR + (255,))
    shake = 0
    # S1 + S2: the District facade, beats 0-12
    if bt < 12:
        u = ease(bt / 12)
        ox = int(lerp(0, FAC_W - W, 0.25 + 0.5*u)); oy = int(lerp(FAC_H - H, 0, u))
        lit = None if bt < 4 else int((bt - 4) / 4 * len(FAC_IDS) * 1.05)
        curxy = None
        if bt >= 8:
            v = (bt - 8) / 4
            p = path([(2050, 820), (1500, 650), (1100, 380), (700, 560), (420, 300), (900, 200)], ease(v)*0.85 + v*0.15)
            curxy = (p[0], p[1])
        draw_facade(fr, ox, oy, lit if lit is not None else 0, curxy, st('fac'), lit_all=bt >= 8)
        if curxy: cursor(fr, *curxy, s=5)
        slam(fr, 'IN THE DISTRICT', 64, W/2, H*0.80, t - tb(0.5), dur=tb(3.4))
        slam(fr, 'EVERY CAT HAS A ROOM', 64, W/2, H*0.80, t - tb(4), dur=tb(3.9))
        slam(fr, 'SOMETHING MOVED', 80, W/2, H*0.80, t - tb(9), dur=tb(2.9))
        watermark(fr)
    # S3 drop: hero close-up, beats 12-16
    elif bt < 16:
        tid = HEROES[0]; px = 1000
        fr.paste(bgcol(tid) + (255,), (0, 0, W, H))
        x, y = (W - px)//2, H - px + 10
        v = (bt - 12) / 4
        pts = [(1980, 300), (1600, 200), (1450, 760), (1000, 1000), (420, 760), (300, 260), (960, 120), (1560, 520)]
        p = path(pts, v)
        scene_tile(fr, tid, px, x, y, p, 'hero0', dead=60)
        cursor(fr, *p, s=6)
        slam(fr, 'THEY SAW IT', 96, W/2, 120, t - tb(12))
        watermark(fr); shake = t - tb(12)
    # S4 rapid hero cuts, beats 16-24 (one per beat)
    elif bt < 24:
        n = int(bt - 16); v = bt - 16 - n
        tid = HEROES[1 + n]; px = 1000
        fr.paste(bgcol(tid) + (255,), (0, 0, W, H))
        x, y = (W - px)//2, H - px + 10
        targets = [(300, 200), (1650, 860), (1700, 160), (230, 900), (960, 90), (1750, 520), (170, 480), (1500, 980)]
        prev = targets[n-1] if n else (960, 1200)
        tg = targets[n]
        k = ease(min(1, v / 0.35))
        p = (lerp(prev[0], tg[0], k) + 30*math.sin(v*9), lerp(prev[1], tg[1], k) + 20*math.cos(v*7))
        scene_tile(fr, tid, px, x, y, p, 'h%d' % n, dead=60)
        cursor(fr, *p, s=6)
        word = 'YOU MOVE' if n < 4 else 'THEY MOVE'
        slam(fr, word, 104, W/2, 120, t - tb(16 + (0 if n < 4 else 4)) if n not in (0, 4) else t - tb(16 + n))
        watermark(fr); shake = t - tb(16 + n)
    # S5 splits 2 -> 4 -> 6, beats 24-32
    elif bt < 32:
        if bt < 26: grid, px, ids = (2, 1), 800, [HEROES[1], HEROES[3]]
        elif bt < 28: grid, px, ids = (2, 2), 400, [126, 235, 196, 45]
        else: grid, px, ids = (3, 2), 400, [273, 108, 332, 50, 79, 141]
        cw, ch = W // grid[0], H // grid[1]
        v = (bt - 24) / 8
        p = (W/2 + 760*math.sin(v*2*math.pi*1.5), H/2 + 380*math.sin(v*2*math.pi*3))
        k = 0
        for r in range(grid[1]):
            for c in range(grid[0]):
                tid = ids[k]
                fr.paste(bgcol(tid) + (255,), (c*cw, r*ch, (c+1)*cw, (r+1)*ch))
                x = c*cw + (cw - px)//2; y = r*ch + ch - px + 6
                scene_tile(fr, tid, px, x, y, p, 's%d_%d' % (len(ids), k), dead=px*0.06)
                k += 1
        d = ImageDraw.Draw(fr)
        for c in range(1, grid[0]): d.rectangle([c*cw-4, 0, c*cw+3, H], fill=CHAR)
        for r in range(1, grid[1]): d.rectangle([0, r*ch-4, W, r*ch+3], fill=CHAR)
        cursor(fr, *p, s=5)
        if bt < 28: slam(fr, 'ONE CURSOR', 96, W/2, H/2, t - tb(24.5), dur=tb(3.4))
        else: slam(fr, 'EVERY CAT', 96, W/2, H/2, t - tb(28.5), dur=tb(3.4))
        watermark(fr)
        shake = t - tb([24, 26, 28][0 if bt < 26 else 1 if bt < 28 else 2])
    # S6 phone + finger, beats 32-40
    elif bt < 40:
        tid = 196
        fr.paste((18, 26, 44, 255), (0, 0, W, H))
        pw, ph = 500, 960; px_ = (W - pw)//2; py_ = (H - ph)//2
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle([px_-6, py_-6, px_+pw+5, py_+ph+5], 60, fill=(0, 0, 0, 255))
        d.rounded_rectangle([px_, py_, px_+pw, py_+ph], 54, fill=(40, 44, 52, 255))
        sx, sy, sw, sh = px_+24, py_+70, pw-48, ph-140
        d.rectangle([sx, sy, sx+sw, sy+sh], fill=bgcol(tid) + (255,))
        d.rounded_rectangle([W//2-60, py_+26, W//2+60, py_+42], 8, fill=(0, 0, 0, 255))
        tpx = 400; tx, ty = sx + (sw - tpx)//2, sy + sh - tpx - 120
        taps = [(sx+60, sy+90), (sx+sw-50, sy+sh-80), (sx+sw-40, sy+100), (sx+50, sy+sh-60), (sx+sw//2, sy+60), (sx+40, sy+sh//2+40), (sx+sw-40, sy+sh//2), (sx+sw//2, sy+sh-40)]
        n = int(bt - 32); v = bt - 32 - n
        prev = taps[n-1] if n else (sx+sw//2, sy+sh+300)
        k = ease(min(1, v/0.4)); p = (lerp(prev[0], taps[n][0], k), lerp(prev[1], taps[n][1], k))
        tapped = v >= 0.4
        scene_tile(fr, tid, tpx, tx, ty, taps[n] if tapped else (st('ph').get('last') or (tx+200, ty+60)), 'phone', dead=20)
        if tapped:
            st('ph')['last'] = taps[n]
            rr = int(10 + (v - 0.4) * 220); al = int(255 * max(0, 1 - (v - 0.4)/0.6))
            d = ImageDraw.Draw(fr)
            d.ellipse([taps[n][0]-rr, taps[n][1]-rr, taps[n][0]+rr, taps[n][1]+rr], outline=(255, 255, 255, al), width=6)
        cursor(fr, p[0], p[1] + (0 if tapped and v < 0.55 else -12), s=6, finger=True)
        slam(fr, 'NO MOUSE?', 72, 370, H/2, t - tb(32.3))
        slam(fr, 'FINGER', 72, W - 360, H/2 - 60, t - tb(36))
        slam(fr, 'WORKS TOO', 64, W - 360, H/2 + 50, t - tb(36.5))
        watermark(fr); shake = t - tb(32) if bt < 33 else -1
    # S7 the wall, beats 40-48
    elif bt < 48:
        px = 200 if bt < 42 else 100 if bt < 44 else 50
        cols = math.ceil(W / px) + 1; rows = math.ceil(H / px) + 1
        offx = (W - cols*px)//2; offy = (H - rows*px)//2
        v = (bt - 40) / 8
        ang = 2*math.pi*(v*1.2 + 1.6*v*v)
        rad = 330 + 120*math.sin(v*5)
        p = (W/2 + rad*math.cos(ang)*1.5, H/2 + rad*math.sin(ang))
        s = st('wall%d' % px)
        k = 0
        for r in range(rows):
            for c in range(cols):
                tid = POOL[(r*37 + c*11 + px) % len(POOL)]
                x, y = offx + c*px, offy + r*px
                fr.paste(bgcol(tid) + (255,), (x, y, x+px, y+px))
                hx, hy = x + px*HX, y + px*HY
                kf = look(s.get(k, 0), hx, hy, p[0], p[1], px*0.25); s[k] = kf
                fr.alpha_composite(frame(tid, kf, px), (x, y)); k += 1
        cursor(fr, *p, s=5)
        slam(fr, 'EVERY CAT', 104, W/2, 140, t - tb(40), dur=tb(3.9))
        slam(fr, 'LOOKS BACK', 104, W/2, H - 140, t - tb(44), dur=tb(3.9))
        watermark(fr)
        shake = t - tb(40 if bt < 42 else 42 if bt < 44 else 44)
    # S8 stop. they look at YOU. beats 48-52
    elif bt < 52:
        px = 100
        cols = math.ceil(W / px) + 1; rows = math.ceil(H / px) + 1
        offx = (W - cols*px)//2; offy = (H - rows*px)//2
        stop = (W/2 + 40, H/2 + 10)
        v = (bt - 48)
        s = st('stare')
        k = 0
        for r in range(rows):
            for c in range(cols):
                tid = POOL[(r*37 + c*11 + 7) % len(POOL)]
                x, y = offx + c*px, offy + r*px
                fr.paste(bgcol(tid) + (255,), (x, y, x+px, y+px))
                hx, hy = x + px*HX, y + px*HY
                dist = math.hypot(hx - stop[0], hy - stop[1])
                if bt < 50 or (bt - 50) * B < dist / 2600:
                    kf = look(s.get(k, 0), hx, hy, stop[0], stop[1], 30)
                else: kf = 0
                s[k] = kf
                fr.alpha_composite(frame(tid, kf, px), (x, y)); k += 1
        if bt < 50: cursor(fr, *stop, s=5)
        dim = Image.new('RGBA', (W, H), (0, 0, 0, 70 if bt >= 50 else 0)); fr.alpha_composite(dim)
        if bt < 50: slam(fr, 'STOP MOVING', 104, W/2, H/2 + 190, t - tb(48.2), dur=tb(1.75))
        else:
            slam(fr, "THEY'RE STILL", 96, W/2, H/2 - 80, t - tb(50))
            slam(fr, 'WATCHING YOU', 96, W/2, H/2 + 60, t - tb(50.5))
        watermark(fr); shake = t - tb(50) if bt >= 50 else -1
    # S9 end card, beats 52-60 + tail
    else:
        fr.paste(CHAR + (255,), (0, 0, W, H))
        lg = logo(980); fr.alpha_composite(lg, ((W - lg.width)//2, 70))
        px = 400; gap = 40; x0 = (W - (4*px + 3*gap))//2; y0 = 330
        v = (bt - 52) / 13
        p = path([(-100, 900), (300, 820), (900, 260), (1500, 860), (1800, 300), (1300, 160), (2100, -100)], v)
        live = bt < 66.5
        d = ImageDraw.Draw(fr)
        for k, tid in enumerate(END4):
            x = x0 + k*(px + gap)
            d.rectangle([x-6, y0-6, x+px+5, y0+px+5], fill=(255, 255, 255, 255))
            fr.paste(bgcol(tid) + (255,), (x, y0, x+px, y0+px))
            scene_tile(fr, tid, px, x, y0, p if live else None, 'end%d' % k, dead=30)
        slam(fr, 'THEY LOOK BACK', 72, W/2, 840, t - tb(52.3), dur=tb(7.7))
        slam(fr, 'WEIRDCATS.XYZ', 56, W/2, 960, t - tb(54), col=(179, 250, 3), dur=tb(5.9))
        slam(fr, 'MINT IS OPEN', 80, W/2, 835, t - tb(60))
        slam(fr, 'OPENSEA.IO/COLLECTION/WEIRDCATS-NFT', 40, W/2, 960, t - tb(60.5), col=(179, 250, 3))
        if live: cursor(fr, *p, s=5)
        shake = t - tb(52) if bt < 60 else t - tb(60)
        fo = t - (DUR - 0.7)
        if fo > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255*min(1, fo/0.6)))))
    # shake on cuts
    if 0 <= shake < 0.14:
        k = int(shake*FPS); o = [(-14, 9), (11, -8), (-6, 5), (3, -2), (0, 0)][min(k, 4)]
        fr = Image.fromarray(np.roll(np.array(fr), (o[1], o[0]), axis=(0, 1)))
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    a, b = int(sys.argv[2]), int(sys.argv[3])
    # state-dependent scenes: warm up from the start of the current scene for continuity
    for fi in range(a, min(b, NF)):
        render(fi).save(f'{out}/{fi:05d}.png', compress_level=1)
