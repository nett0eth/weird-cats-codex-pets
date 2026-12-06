# SOON v2: GPT son (lying in a puddle of tears, no cigar) + OpenSea-marketplace-style laptop screen.
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.argv = [sys.argv[0]] + sys.argv[1:]
import compose as C

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out2'
SON_PNG = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
W = C.W

def load_son(p, width=480):
    im = Image.open(p).convert('RGBA'); a = np.asarray(im).copy()
    rgb = a[..., :3].astype(int)
    green = (rgb[..., 1] > 170) & (rgb[..., 0] < 120) & (rgb[..., 2] < 120)
    lab, _ = ndi.label(green); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    bg = ndi.binary_dilation(bg, iterations=1) & (rgb[..., 1] > rgb[..., 0] + 40) & (rgb[..., 1] > rgb[..., 2] + 40) | bg
    a[bg, 3] = 0
    out = Image.fromarray(a); out = out.crop(out.getchannel('A').getbbox())
    return out.resize((width, round(out.height * width / out.width)), Image.NEAREST)

# ---------- laptop (hi-res) ----------
X0, Y0, SW, SH = 664, 492, 336, 214
BG, PANEL, GREY, LG, WHITE, BLUE = (18, 18, 24), (32, 34, 44), (70, 74, 88), (130, 136, 150), (255, 255, 255), C.OS_BLUE
OSI = C.os_symbol(2)
T_OS = C.text_img('OPENSEA', 2, WHITE)
T_NAME = C.text_img('WEIRD CATS', 2, WHITE)
T_BUY = C.text_img('BUY', 1, WHITE)
AV = C.cell(0, 0, 1)
CARDS = [C.cell(r, c, 1) for r, c in ((0, 0), (3, 1), (6, 2), (9, 0), (2, 3))]

def laptop(fr, t):
    d = ImageDraw.Draw(fr)
    # base (keyboard deck) in perspective + shadow
    by = Y0 + SH + 12
    d.polygon([(X0 - 30, by + 54), (X0 + SW + 30, by + 54), (X0 + SW + 40, by + 62), (X0 - 40, by + 62)], fill=(6, 8, 14, 255))
    d.polygon([(X0 - 10, by), (X0 + SW + 10, by), (X0 + SW + 34, by + 54), (X0 - 34, by + 54)], fill=(150, 156, 168, 255), outline=C.INK + (255,), width=4)
    for k in range(4):
        y = by + 10 + k * 10; inset = 10 - k * 6
        d.line([(X0 + inset + 6, y), (X0 + SW - inset - 6, y)], fill=(112, 118, 132, 255), width=4)
    d.rectangle([X0 + SW // 2 - 40, by + 44, X0 + SW // 2 + 40, by + 50], fill=(120, 126, 140, 255))
    # lid
    d.rectangle([X0 - 12, Y0 - 12, X0 + SW + 12, by], fill=(40, 44, 54, 255), outline=C.INK + (255,), width=4)
    d.rectangle([X0, Y0, X0 + SW, Y0 + SH], fill=BG + (255,))
    x, y = X0, Y0
    # top nav
    d.rectangle([x, y, x + SW, y + 30], fill=(24, 24, 32, 255))
    fr.alpha_composite(OSI, (x + 6, y + 2))
    fr.alpha_composite(T_OS, (x + 38, y + 8))
    d.rectangle([x + 130, y + 8, x + 262, y + 22], fill=PANEL + (255,))
    d.rectangle([x + 136, y + 13, x + 190, y + 16], fill=GREY + (255,))
    d.rectangle([x + 272, y + 7, x + SW - 8, y + 23], fill=BLUE + (255,))
    d.rectangle([x + 280, y + 13, x + SW - 16, y + 16], fill=WHITE + (255,))
    # banner + avatar + name + verified badge
    d.rectangle([x, y + 30, x + SW, y + 66], fill=(26, 54, 98, 255))
    for i in range(0, SW, 24): d.rectangle([x + i + 6, y + 40 + (i // 24 % 3) * 7, x + i + 9, y + 43 + (i // 24 % 3) * 7], fill=(70, 110, 170, 255))
    d.rectangle([x + 10, y + 46, x + 52, y + 88], fill=WHITE + (255,))
    d.rectangle([x + 12, y + 48, x + 50, y + 86], fill=(20, 30, 50, 255))
    av = AV.resize((36, round(AV.height * 36 / AV.width)), Image.NEAREST); fr.alpha_composite(av, (x + 13, y + 49))
    fr.alpha_composite(T_NAME, (x + 60, y + 72))
    bx = x + 60 + T_NAME.width + 6
    d.ellipse([bx, y + 71, bx + 14, y + 85], fill=BLUE + (255,))
    d.line([(bx + 4, y + 78), (bx + 6, y + 81), (bx + 11, y + 75)], fill=WHITE + (255,), width=2)
    # stats row: label + value bars (no numbers) + red falling floor line
    for i in range(4):
        sx = x + 12 + i * 62
        d.rectangle([sx, y + 96, sx + 30, y + 99], fill=GREY + (255,))
        d.rectangle([sx, y + 104, sx + 44, y + 110], fill=LG + (255,))
    pts = [(x + 262, y + 94), (x + 276, y + 97), (x + 288, y + 95), (x + 300, y + 103), (x + 314, y + 106), (x + 328, y + 114)]
    d.line(pts, fill=(235, 70, 70, 255), width=3)
    d.polygon([(x + 322, y + 114), (x + 330, y + 108), (x + 331, y + 117)], fill=(235, 70, 70, 255))
    # tabs
    d.line([(x, y + 122), (x + SW, y + 122)], fill=PANEL + (255,), width=2)
    d.rectangle([x + 12, y + 115, x + 46, y + 118], fill=WHITE + (255,)); d.rectangle([x + 12, y + 121, x + 46, y + 123], fill=WHITE + (255,))
    d.rectangle([x + 58, y + 115, x + 92, y + 118], fill=GREY + (255,))
    # item grid
    hv = (t // 6) % 5
    for i, im in enumerate(CARDS):
        cx = x + 8 + i * 65; cy = y + 130
        d.rectangle([cx, cy, cx + 59, cy + 80], fill=PANEL + (255,), outline=(BLUE if i == hv else PANEL) + (255,), width=2)
        d.rectangle([cx + 3, cy + 3, cx + 56, cy + 50], fill=(24, 40, 72, 255))
        th = im.resize((44, round(im.height * 44 / im.width)), Image.NEAREST); fr.alpha_composite(th, (cx + 8, cy + 4))
        d.rectangle([cx + 5, cy + 55, cx + 40, cy + 58], fill=LG + (255,))
        d.rectangle([cx + 5, cy + 62, cx + 28, cy + 65], fill=GREY + (255,))
        if i == hv:
            d.rectangle([cx + 3, cy + 68, cx + 56, cy + 78], fill=BLUE + (255,)); fr.alpha_composite(T_BUY, (cx + 21, cy + 70))

SON_IMG = load_son(SON_PNG) if SON_PNG else None
SX, SY = 150, 0

def frame(t):
    lo = C.base(); d = ImageDraw.Draw(lo); C.papers(d)
    fr = C.big(lo)
    dad = C.DAD[(t // 3) % len(C.DAD)]
    fr.alpha_composite(dad, (round(62 * 4 - dad.width / 2), C.FLOOR_Y * 4 - dad.height + 4))
    lo2 = Image.new('RGBA', (C.L, C.L), (0, 0, 0, 0)); C.door_panel(ImageDraw.Draw(lo2)); fr.alpha_composite(lo2.resize((W, W), Image.NEAREST))
    laptop(fr, t)
    son = SON_IMG if SON_IMG is not None else C.SON[0]
    sy = 930 - son.height + (2 if (t // 6) % 2 else 0) * 0
    # breathing: squash 1 px row every other beat
    if (t // 6) % 2: son = son.resize((son.width, son.height - 4), Image.NEAREST); sy += 4
    fr.alpha_composite(son, (SX, sy))
    dd = ImageDraw.Draw(fr)
    for k, fx in enumerate((0.215, 0.405)):
        ph = ((t + k * 6) % 12) / 12
        dx = SX + round(son.width * fx); dy = sy + round(son.height * (0.60 + 0.26 * ph))
        dd.rectangle([dx - 5, dy - 8, dx + 5, dy + 6], fill=(60, 170, 255, 255)); dd.rectangle([dx - 5, dy - 8, dx - 2, dy - 2], fill=(220, 245, 255, 255))
    fr.alpha_composite(C.MARK, (24, 22))
    fr.alpha_composite(C.CAP1, (round(W / 2 - C.CAP1.width / 2), 96))
    if t >= 10:
        k = min(1, (t - 10) / 3); s = C.SOON if k >= 1 else C.SOON.resize((max(2, round(C.SOON.width * (1.4 - .4 * k))), max(2, round(C.SOON.height * (1.4 - .4 * k)))), Image.NEAREST)
        fr.alpha_composite(s, (round(SX + son.width / 2 - s.width / 2), round(978 - s.height / 2)))
    return fr.convert('RGB')

if __name__ == '__main__':
    frames = [frame(t) for t in range(C.N)]
    for i, f in enumerate(frames): f.save(f'{OUT}/f{i:03d}.png')
    frames[30].save(f'{OUT}/still.png')
