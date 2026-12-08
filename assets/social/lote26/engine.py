"""Batch 26 engine: Codex Pets follow the cursor on a crypto screen.
Master 1024x1024. Scene drawn on a 256 logical grid, nearest x4. Cat = original
9-direction head sheets (400 cells) at 2x nearest, whole-sprite moves only."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
sys.path.insert(0, '.')
import caption_v3 as C

# ---- extra glyphs (same 2-unit stem style) ----
C.G.update({
'K': ['##..##', '##.##.', '####..', '###...', '####..', '##.##.', '##..##'],
'J': ['....##', '....##', '....##', '....##', '##..##', '##..##', '.####.'],
'X': ['##..##', '##..##', '.####.', '..##..', '.####.', '##..##', '##..##'],
'Z': ['######', '....##', '...##.', '..##..', '.##...', '##....', '######'],
'!': ['##', '##', '##', '##', '##', '..', '##'],
'$': ['..##..', '.#####', '##.#..', '.####.', '..#.##', '#####.', '..##..'],
'%': ['##..##', '##.##.', '...##.', '..##..', '.##...', '.##.##', '##..##'],
'+': ['......', '..##..', '..##..', '######', '..##..', '..##..', '......'],
'-': ['....', '....', '....', '####', '....', '....', '....'],
'0': ['.####.', '##..##', '##.###', '######', '###.##', '##..##', '.####.'],
'1': ['.##.', '###.', '.##.', '.##.', '.##.', '.##.', '####'],
'2': ['.####.', '##..##', '....##', '...##.', '..##..', '.##...', '######'],
'3': ['#####.', '....##', '....##', '.####.', '....##', '....##', '#####.'],
'4': ['##..##', '##..##', '##..##', '######', '....##', '....##', '....##'],
'5': ['######', '##....', '#####.', '....##', '....##', '##..##', '.####.'],
'6': ['.####.', '##....', '##....', '#####.', '##..##', '##..##', '.####.'],
'7': ['######', '....##', '...##.', '..##..', '..##..', '..##..', '..##..'],
'8': ['.####.', '##..##', '##..##', '.####.', '##..##', '##..##', '.####.'],
'9': ['.####.', '##..##', '##..##', '.#####', '....##', '....##', '.####.'],
',': ['..', '..', '..', '..', '..', '##', '#.'],
})

M = 1024; L = 256; K = 4
NAVY = (16, 24, 52); NAVY2 = (20, 30, 64); CHAR = (12, 13, 15)
BEZ = (44, 48, 58); BEZ_HI = (70, 76, 90); BLACK = (0, 0, 0); WHITE = (255, 255, 255)
GRID = (24, 28, 36); GREEN = (46, 214, 98); GREEN_D = (20, 120, 56); RED = (240, 56, 63); RED_D = (130, 24, 30)
WOOD = (120, 80, 48); WOOD_HI = (150, 104, 62); WOOD_D = (84, 54, 32); YEL = (252, 212, 40); GREY = (150, 156, 170)

# screen rect in logical px (inside bezel)
SX0, SY0, SX1, SY1 = 22, 26, 234, 122
DESK_Y = 196  # logical y of desk surface


def text_grid(s):
    return C.glyph_grid(s)


def draw_text(img, s, x, y, col=WHITE, unit=1, center=False, shadow=None):
    """Draw glyph text on a logical image (unit = logical px)."""
    g = text_grid(s); h, w = g.shape
    if center: x = x - (w * unit) // 2
    px = img.load()
    for yy in range(h):
        for xx in range(w):
            if g[yy, xx]:
                for a in range(unit):
                    for b in range(unit):
                        X, Y = x + xx * unit + b, y + yy * unit + a
                        if shadow is not None and 0 <= X + 1 < img.width and 0 <= Y + 1 < img.height:
                            pass
                        if 0 <= X < img.width and 0 <= Y < img.height:
                            px[X, Y] = col if img.mode == 'RGB' else col + (255,)
    return w * unit


def text_w(s, unit=1):
    return C.text_units(s) * unit


def room(screen_fn=None, dim=0.0):
    """Logical 256 room: navy wall, monitor, desk. screen_fn(img) draws on the screen area."""
    im = Image.new('RGB', (L, L), NAVY); d = ImageDraw.Draw(im)
    # wall pattern: sparse darker pixels grid
    for y in range(4, DESK_Y, 8):
        for x in range((y // 8) % 2 * 4, L, 8):
            d.point((x, y), fill=NAVY2)
    # monitor bezel
    d.rectangle((SX0 - 7, SY0 - 7, SX1 + 7, SY1 + 9), fill=BLACK)
    d.rectangle((SX0 - 6, SY0 - 6, SX1 + 6, SY1 + 8), fill=BEZ)
    d.line((SX0 - 6, SY0 - 6, SX1 + 6, SY0 - 6), fill=BEZ_HI)
    d.rectangle((SX0 - 1, SY0 - 1, SX1 + 1, SY1 + 1), fill=BLACK)
    d.rectangle((SX0, SY0, SX1, SY1), fill=CHAR)
    d.point((128, SY1 + 5), fill=GREEN)  # power led
    # stand
    d.rectangle((116, SY1 + 9, 140, 150), fill=BLACK); d.rectangle((118, SY1 + 9, 138, 150), fill=BEZ)
    # desk
    d.rectangle((0, DESK_Y - 1, L, L), fill=BLACK)
    d.rectangle((0, DESK_Y, L, L), fill=WOOD_D)
    d.rectangle((0, DESK_Y, L, DESK_Y + 3), fill=WOOD_HI)
    d.rectangle((0, DESK_Y + 4, L, DESK_Y + 9), fill=WOOD)
    for x in range(10, L, 37):
        d.line((x, DESK_Y + 14, x + 14, DESK_Y + 14), fill=WOOD)
    # wall/desk back edge shadow
    d.line((0, DESK_Y - 2, L, DESK_Y - 2), fill=(10, 14, 32))
    # stand foot on a back shelf? keep simple: base plate behind cat area
    d.rectangle((100, 150, 156, 154), fill=BLACK); d.rectangle((101, 150, 155, 153), fill=BEZ)
    if screen_fn:
        scr = Image.new('RGB', (SX1 - SX0 + 1, SY1 - SY0 + 1), CHAR)
        screen_fn(scr)
        if dim > 0:
            scr = Image.blend(scr, Image.new('RGB', scr.size, (4, 4, 6)), dim)
        im.paste(scr, (SX0, SY0))
    return im


def chart_grid(scr, step=12):
    d = ImageDraw.Draw(scr)
    for x in range(4, scr.width, step): d.line((x, 0, x, scr.height), fill=GRID)
    for y in range(6, scr.height, step): d.line((0, y, scr.width, y), fill=GRID)


def candle(d, x, o, c, hi, lo, w=5):
    col = GREEN if c <= o else RED  # y grows down: smaller y = higher price
    d.line((x + w // 2, hi, x + w // 2, lo), fill=col)
    d.rectangle((x, min(o, c), x + w - 1, max(o, c, min(o, c) + 1)), fill=col)


def button(d, img, x0, y0, x1, y1, label, col, colD, hover=False, press=False):
    d.rectangle((x0, y0, x1, y1), fill=BLACK)
    yo = 1 if press else 0
    d.rectangle((x0 + 1, y0 + 1 + yo, x1 - 1, y1 - 1), fill=colD)
    d.rectangle((x0 + 1, y0 + 1 + yo, x1 - 1, y1 - 2 - (0 if press else 1)), fill=col if not hover else tuple(min(255, v + 40) for v in col))
    tw = text_w(label)
    draw_text(img, label, (x0 + x1) // 2 - tw // 2 + 1, (y0 + y1) // 2 - 3 + yo, WHITE)
    if hover:
        d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), outline=WHITE)


# ---- cursor (logical 1 px = 4 master) ----
ARROW = [
    "X...........",
    "XX..........",
    "XOX.........",
    "XOOX........",
    "XOOOX.......",
    "XOOOOX......",
    "XOOOOOX.....",
    "XOOOOOOX....",
    "XOOOOOOOX...",
    "XOOOOOOOOX..",
    "XOOOOOXXXXX.",
    "XOOXOOX.....",
    "XOX.XOOX....",
    "XX..XOOX....",
    "X....XOOX...",
    ".....XOOX...",
    "......XX....",
]


def cursor_img(scale=K, pressed=False):
    h = len(ARROW); w = len(ARROW[0])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); p = im.load()
    for y, r in enumerate(ARROW):
        for x, ch in enumerate(r):
            if ch == 'X': p[x, y] = (0, 0, 0, 255)
            elif ch == 'O': p[x, y] = (255, 255, 255, 255) if not pressed else (210, 210, 210, 255)
    s = scale if not pressed else scale - 1
    im = im.resize((w * s, h * s), Image.NEAREST)
    return im


CUR = cursor_img(); CUR_P = cursor_img(pressed=True)

# ---- cat sheets ----
SHEETS = {}


def despeck(cell):
    a = cell.copy(); al = a[..., 3] > 0
    lab, n = ndi.label(al, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndi.sum(al, lab, range(1, n + 1)); main = int(np.argmax(sizes)) + 1
        near = ndi.binary_dilation(lab == main, iterations=6)
        for i, s in enumerate(sizes):
            k = i + 1
            if k != main and s < 0.02 * sizes.max() and not ((lab == k) & near).any():
                a[lab == k, 3] = 0
    return a


def cell(pid, d, scale=2):
    key = (pid, d, scale)
    if key not in SHEETS:
        sh = np.array(Image.open(f'sprites/{pid}.png').convert('RGBA'))
        y, x = (d // 3) * 400, (d % 3) * 400
        c = despeck(sh[y:y + 400, x:x + 400])
        im = Image.fromarray(c)
        SHEETS[key] = im.resize((400 * scale, 400 * scale), Image.NEAREST)
    return SHEETS[key]


ANCH = (202, 394)  # paw anchor inside a 400 cell


def look(hx, hy, cx, cy, dead=60):
    dx, dy = cx - hx, cy - hy
    if math.hypot(dx, dy) < dead: return 4
    sec = round(math.atan2(dy, dx) / (math.pi / 4)) % 8
    return [5, 8, 7, 6, 3, 0, 1, 2][sec]


def cat_head(px, py, scale=2):
    """master coords of head centre for a cat whose paw anchor is at (px,py)."""
    return px, py - (394 - 250) * scale


def paste_cat(fr, pid, d, px, py, scale=2):
    c = cell(pid, d, scale)
    fr.alpha_composite(c, (int(round(px - ANCH[0] * scale)), int(round(py - ANCH[1] * scale))))


def shadow(fr, px, py, w=300, lift=0):
    """soft pixel shadow under the cat on the desk (shrinks when lifted)."""
    k = max(0.35, 1 - lift / 300)
    sw = int(w * k / 8) * 8
    lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((px - sw // 2, py - 8, px + sw // 2, py + 8), fill=(0, 0, 0, 90))
    d.rectangle((px - sw // 2 + 16, py - 12, px + sw // 2 - 16, py + 12), fill=(0, 0, 0, 60))
    fr.alpha_composite(lay)


LOGO = Image.open('weirdcats-logo.png').convert('RGBA')


def watermark(fr):
    w = round(M * 0.23); h = round(LOGO.height * w / LOGO.width)
    lg = LOGO.resize((w, h), Image.LANCZOS)
    m = round(M * 0.027)
    sh = Image.new('RGBA', lg.size, (0, 0, 0, 0)); sh.putalpha(lg.getchannel('A'))
    fr.alpha_composite(sh, (m + 1, m + 1)); fr.alpha_composite(lg, (m, m))


def caption(fr, text, unit=None):
    if unit is None:
        unit = 10
        while C.text_units(text) * unit > 0.86 * M: unit -= 1
    return C.apply_caption(fr, text, unit, bottom=28)


def up(im):
    return im.resize((im.width * K, im.height * K), Image.NEAREST).convert('RGBA')


def burst(fr, x, y, r, col=WHITE, n=8):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i * 2 * math.pi / n
        x0, y0 = x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5
        x1, y1 = x + math.cos(a) * r, y + math.sin(a) * r
        for t in np.linspace(0, 1, 8):
            xx = int((x0 + (x1 - x0) * t) / 8) * 8; yy = int((y0 + (y1 - y0) * t) / 8) * 8
            d.rectangle((xx - 4, yy - 4, xx + 4, yy + 4), fill=BLACK)
        for t in np.linspace(0, 1, 8):
            xx = int((x0 + (x1 - x0) * t) / 8) * 8; yy = int((y0 + (y1 - y0) * t) / 8) * 8
            d.rectangle((xx - 2, yy - 2, xx + 2, yy + 2), fill=col)


def big_text(fr, s, cx, cy, unit, col=WHITE):
    """Pixel text with black outline, centred."""
    lay = Image.new('RGBA', fr.size, (0, 0, 0, 0))
    g = C.glyph_grid(s); h, w = g.shape
    x0 = int(cx - w * unit / 2); y0 = int(cy - h * unit / 2)
    big = np.repeat(np.repeat(g, unit, 0), unit, 1)
    white = np.zeros((M, M), bool)
    ys, xs = slice(max(0, y0), min(M, y0 + h * unit)), slice(max(0, x0), min(M, x0 + w * unit))
    white[ys, xs] = big[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    o = max(3, unit // 2)
    black = ndi.binary_dilation(white, structure=np.ones((2 * o + 1, 2 * o + 1), bool))
    fr.paste((0, 0, 0, 255), (0, 0), Image.fromarray((black * 255).astype('uint8')))
    fr.paste(col + (255,), (0, 0), Image.fromarray((white * 255).astype('uint8')))


def save_gif(frames, path, fps=15, size=None):
    ims = []
    for f in frames:
        f = f.convert('RGB')
        if size: f = f.resize((size, size), Image.NEAREST)
        ims.append(f)
    # shared adaptive palette from a sample of frames
    sample = Image.new('RGB', (ims[0].width, ims[0].height * 4))
    for i, k in enumerate(np.linspace(0, len(ims) - 1, 4).astype(int)):
        sample.paste(ims[k], (0, ims[0].height * i))
    pal = sample.quantize(colors=255, method=Image.MEDIANCUT, dither=Image.NONE)
    q = [im.quantize(palette=pal, dither=Image.NONE) for im in ims]
    q[0].save(path, save_all=True, append_images=q[1:], duration=int(1000 / fps), loop=0, optimize=False, disposal=1)
