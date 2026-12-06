# Weird Cats meme "SOON" (passed-out worker meme). Props drawn in code at 256 px and scaled 4x nearest;
# both cats = canonical Smoke (Codex Pet 04) site atlas cells, pasted 2x nearest (son rotated 90 deg, untouched pixels).
import math, sys, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import font

W, L, FPS, N = 1024, 256, 12, 48
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
SHEET = Image.open('/tmp/sheet.png').convert('RGBA')
LOGO = Image.open('/mnt/user-data/uploads/Claude Code/weirdcats-31m-giphy/a/weird-cats-logo-2026.png').convert('RGBA')

def cell(r, c, s=2):
    cl = SHEET.crop((c * 192, r * 208, c * 192 + 192, r * 208 + 208))
    a = np.asarray(cl).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    cl = Image.fromarray(a); cl = cl.crop(cl.getchannel('A').getbbox())
    return cl.resize((cl.width * s, cl.height * s), Image.NEAREST)

# ---------- palette (navy / charcoal, no purple) ----------
WALL, WALL2 = (22, 30, 52), (26, 36, 62)
FLOOR, FLOOR2 = (14, 18, 30), (18, 23, 38)
WOOD, WOODD, WOODL = (92, 58, 34), (60, 38, 22), (128, 84, 48)
HALL = (255, 214, 130)
INK = (8, 8, 12)
PAPER, PAPERS, LINE = (236, 236, 228), (180, 184, 190), (120, 128, 140)
DROOL = (90, 190, 255)
OS_BLUE = (32, 129, 226)

FLOOR_Y = 168  # low-res floor line
SX, SY = 370, 598            # son top-left (hi-res)
PX, PY = (370 + 30) // 4, (598 + 316) // 4    # drool puddle centre (low-res), under the cheek
MX, MY = 370 + 148, 598 + 190

def base():
    im = Image.new('RGB', (L, L), WALL); d = ImageDraw.Draw(im)
    for x in range(0, L, 16): d.line([(x, 0), (x, FLOOR_Y - 1)], fill=WALL2)       # wallpaper stripes
    d.rectangle([0, FLOOR_Y, L, L], fill=FLOOR)
    for y in range(FLOOR_Y + 6, L, 12): d.line([(0, y), (L, y)], fill=FLOOR2)
    d.rectangle([0, FLOOR_Y - 3, L, FLOOR_Y - 1], fill=(34, 44, 72))              # baseboard
    # door frame + lit hallway
    x0, x1, y0 = 26, 98, 56
    d.rectangle([x0 - 4, y0 - 4, x1 + 4, FLOOR_Y], fill=WOODD)
    d.rectangle([x0, y0, x1, FLOOR_Y], fill=HALL)
    d.rectangle([x0, FLOOR_Y - 18, x1, FLOOR_Y], fill=(230, 180, 100))
    return im

def door_panel(d):
    # door swung open toward the viewer, hinged at the right edge of the frame (like the meme)
    x1, y0 = 98, 56
    poly = [(x1 + 2, y0 - 2), (x1 + 30, y0 + 8), (x1 + 30, FLOOR_Y + 10), (x1 + 2, FLOOR_Y)]
    d.polygon(poly, fill=WOOD, outline=INK)
    d.polygon([(x1 + 8, y0 + 10), (x1 + 25, y0 + 16), (x1 + 25, y0 + 52), (x1 + 8, y0 + 48)], outline=WOODD)
    d.polygon([(x1 + 8, y0 + 62), (x1 + 25, y0 + 66), (x1 + 25, FLOOR_Y - 6), (x1 + 8, FLOOR_Y - 10)], outline=WOODD)
    d.rectangle([x1 + 24, y0 + 58, x1 + 26, y0 + 61], fill=(230, 190, 60))

PAPERS_L = [(40, 214, 14, 10, -12), (22, 186, 12, 9, 18), (150, 180, 11, 8, 30), (196, 248, 13, 9, -20),
            (200, 226, 10, 8, 8), (236, 240, 12, 9, -32), (64, 244, 11, 8, 25), (238, 214, 10, 7, 14), (30, 248, 9, 7, -40)]
def papers(d):
    for cx, cy, w, h, ang in PAPERS_L:
        a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        pts = [(cx + ca * x - sa * y, cy + sa * x + ca * y) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
        d.polygon([(p[0] + 1, p[1] + 1) for p in pts], fill=(6, 8, 14))
        d.polygon(pts, fill=PAPER, outline=PAPERS)
        for k in (-2, 0, 2):
            p0 = (cx + ca * (-w/2 + 2) - sa * k, cy + sa * (-w/2 + 2) + ca * k)
            p1 = (cx + ca * (w/2 - 3) - sa * k, cy + sa * (w/2 - 3) + ca * k)
            d.line([p0, p1], fill=LINE)

# laptop (open, facing viewer a bit) with the OpenSea collection page
LX, LY = 186, 166   # top-left of screen (low-res)
SW, SH = 50, 34
def laptop(d, t):
    d.polygon([(LX - 6, LY + SH + 2), (LX + SW + 6, LY + SH + 2), (LX + SW + 12, LY + SH + 14), (LX - 12, LY + SH + 14)], fill=(150, 156, 168), outline=INK)
    for k in range(3): d.line([(LX - 4 + k * 2, LY + SH + 5 + k * 3), (LX + SW + 4 - k * 2 + 4, LY + SH + 5 + k * 3)], fill=(120, 126, 138))
    d.rectangle([LX - 3, LY - 3, LX + SW + 3, LY + SH + 2], fill=(40, 44, 54), outline=INK)
    d.rectangle([LX, LY, LX + SW, LY + SH], fill=(16, 22, 34))
    d.rectangle([LX, LY, LX + SW, LY + 4], fill=(28, 36, 52))
    if (t // 6) % 2 == 0: d.rectangle([LX + 40, LY + 1, LX + 47, LY + 2], fill=OS_BLUE)

OS_SYM = [
'....bbbbb....',
'..bbbbbbbbb..',
'.bbbbbwbbbbb.',
'.bbbbwwbwbbb.',
'bbbbwwwbwwbbb',
'bbbwwwwbwwwbb',
'bbwwwwwbwwwbb',
'bbbbbbbbbbbbb',
'bwwwwwwwwwwwb',
'.bwwwwwwwwwb.',
'.bbbbbbbbbbb.',
'..bbbbbbbbb..',
'....bbbbb....']
def os_symbol(u=4):
    h = len(OS_SYM); w = len(OS_SYM[0]); im = Image.new('RGBA', (w * u, h * u), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y, row in enumerate(OS_SYM):
        for x, c in enumerate(row):
            if c != '.': d.rectangle([x * u, y * u, x * u + u - 1, y * u + u - 1], fill=OS_BLUE if c == 'b' else (255, 255, 255))
    return im
def text_img(t, u, col):
    m = font.mask(t, u); a = np.zeros(m.shape + (4,), np.uint8); a[m] = col + (255,); return Image.fromarray(a)

def big(im): return im.resize((W, W), Image.NEAREST).convert('RGBA')

def caption(text, u, outline=4, col=(255, 255, 255)):
    m = font.mask(text, u); pad = outline + 10
    b = np.zeros((m.shape[0] + 2 * pad, m.shape[1] + 2 * pad), bool); b[pad:-pad, pad:-pad] = m
    out = ndi.binary_dilation(b, np.ones((2 * outline + 1, 2 * outline + 1), bool))
    sh = Image.fromarray((out * 170).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    im = Image.new('RGBA', out.shape[::-1], (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 255)); lay.putalpha(sh)
    im.alpha_composite(lay, (0, 6))
    a = np.asarray(im).copy(); a[out] = (0, 0, 0, 255); a[b] = col + (255,)
    return Image.fromarray(a)

def logo_mark(w=230):
    lg = LOGO.crop(LOGO.getchannel('A').getbbox()); lg = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
    sh = Image.new('RGBA', lg.size, (0, 0, 0, 0)); sh.putalpha(lg.getchannel('A'))
    m = Image.new('RGBA', (lg.width + 8, lg.height + 8), (0, 0, 0, 0)); m.alpha_composite(sh, (4, 4))
    m = m.filter(ImageFilter.MaxFilter(5)); m.alpha_composite(lg, (2, 2)); return m

MARK = logo_mark()
CAP1 = caption("DAD: SOLD OUT YET, SON?", 6)
SOON = caption("SOON", 10, outline=5, col=(255, 233, 0))
DAD = [cell(0, c) for c in range(7)]
SON = [cell(5, c).rotate(90, expand=True) for c in (1, 2, 5)]
THUMBS = [cell(r, 0, 1) for r in (0, 3, 6, 9)]
OSI = os_symbol(4)
NAME = text_img('WEIRD CATS', 2, (255, 255, 255))

def frame(t):
    lo = base(); d = ImageDraw.Draw(lo)
    papers(d)
    # drool puddle under the son's face (grows / shrinks)
    pr = 8 + (1 if (t // 8) % 2 else 0)
    d.ellipse([PX - pr * 2, PY - pr // 2, PX + pr * 2, PY + pr // 2], fill=(60, 140, 220))
    d.ellipse([PX - pr, PY - pr // 3 - 1, PX + pr, PY], fill=DROOL)
    laptop(d, t)
    fr = big(lo)
    # dad in the doorway (behind the door panel)
    dad = DAD[(t // 3) % len(DAD)]
    fr.alpha_composite(dad, (round(62 * 4 - dad.width / 2), FLOOR_Y * 4 - dad.height + 4))
    lo2 = Image.new('RGBA', (L, L), (0, 0, 0, 0)); door_panel(ImageDraw.Draw(lo2)); fr.alpha_composite(lo2.resize((W, W), Image.NEAREST))
    # son passed out on the floor, head left
    son = SON[(t // 4) % len(SON)]
    fr.alpha_composite(son, (SX, SY))
    # drool: from the mouth down the cheek to the puddle
    dd = ImageDraw.Draw(fr)
    drip = (t % 12) // 2
    dd.rectangle([MX - 4, MY, MX + 4, MY + 8 + drip * 5], fill=DROOL + (255,))
    dd.rectangle([MX - 4, MY, MX - 1, MY + 8 + drip * 5], fill=(170, 230, 255, 255))
    # laptop screen: OpenSea-style collection page (symbol + name, falling line, item cards)
    sx, sy = LX * 4, LY * 4
    dd.rectangle([sx + 4, sy + 22, sx + SW * 4 - 4, sy + 70], fill=(24, 40, 72, 255))
    fr.alpha_composite(OSI, (sx + 10, sy + 20))
    fr.alpha_composite(NAME, (sx + 66, sy + 30))
    ch = [(sx + 66, sy + 54), (sx + 90, sy + 56), (sx + 110, sy + 54), (sx + 130, sy + 60), (sx + 150, sy + 62), (sx + 180, sy + 68)]
    dd.line(ch, fill=(235, 70, 70, 255), width=4)
    for i, th in enumerate(THUMBS):
        x = sx + 8 + i * 48; y = sy + 80
        dd.rectangle([x, y, x + 42, y + 54], fill=(28, 36, 52, 255))
        tt = th.resize((38, round(th.height * 38 / th.width)), Image.NEAREST)
        fr.alpha_composite(tt, (x + 2, y + 4))
        dd.rectangle([x + 4, y + 48, x + 30, y + 50], fill=(110, 120, 140, 255))
    fr.alpha_composite(MARK, (24, 22))
    fr.alpha_composite(CAP1, (round(W / 2 - CAP1.width / 2), 96))
    if t >= 10:
        k = min(1, (t - 10) / 3); s = SOON if k >= 1 else SOON.resize((max(2, round(SOON.width * (1.4 - .4 * k))), max(2, round(SOON.height * (1.4 - .4 * k)))), Image.NEAREST)
        fr.alpha_composite(s, (round(SX + 165 - s.width / 2), round(975 - s.height / 2)))
    return fr.convert('RGB')

if __name__ == '__main__':
    frames = [frame(t) for t in range(N)]
    for i, f in enumerate(frames): f.save(f'{OUT}/f{i:03d}.png')
    frames[30].save(f'{OUT}/still.png')
