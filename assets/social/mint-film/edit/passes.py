# passes.py : the site's boarding pass "A · Noite" (weirdcats.xyz), drawn in PIL at 1200x630 for the mint film.
# card(i) -> BGRA float32 (with glow margin), stamp(i) -> BGRA float32 rubber stamp, slot centre in card px.
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pet
S = '/tmp/claude-0/-home-user/95c0901b-1c93-51bb-a0fd-cb8cc09723d1/scratchpad/'
PXF = S + 'src/PixelifyWC6-Bold.ttf'; LBF = S + 'src/Silkscreen-Bold.ttf'
RB = ['#ff453a', '#ff9f0a', '#ffe900', '#64ff00', '#00eadb', '#2f7dff']
PH = [dict(g='1', lines=['FREE', 'MINT'], ink='#ffd400', when='THU 3 DEC  14:00 UTC', pet=7, name='FREE MINT'),
      dict(g='2', lines=['GTD'], ink='#00d9cc', when='THU 3 DEC  20:00 UTC', pet=9, name='GTD'),
      dict(g='3', lines=['FCFS'], ink='#64e000', when='FRI 4 DEC  14:00 UTC', pet=10, name='FCFS'),
      dict(g='4', lines=['PUBLIC'], ink='#2f9bff', when='FRI 4 DEC  20:00 UTC', pet=4, name='PUBLIC')]
M = 44                               # glow margin around the card
X, Y, W, H, SX, SW = 56, 66, 1080, 490, 856, 280
CW, CH = 1200, 630
def F(p, s): return ImageFont.truetype(p, s)
def rng(seed):
    r = np.random.default_rng(seed); return lambda: float(r.random())

def frame(d, x, y, w, h, t):
    b = math.ceil(w / 6); v = math.ceil(h / 6)
    for i, c in enumerate(RB):
        d.rectangle([x + i * b, y, x + min(w, (i + 1) * b) - 1, y + t - 1], fill=c)
        d.rectangle([x + w - min(w, (i + 1) * b), y + h - t, x + w - i * b - 1, y + h - 1], fill=c)
        d.rectangle([x + w - t, y + i * v, x + w - 1, y + min(h, (i + 1) * v) - 1], fill=c)
        d.rectangle([x, y + h - min(h, (i + 1) * v), x + t - 1, y + h - i * v - 1], fill=c)

def rbbar(d, x, y, w, h):
    b = w / 6
    for i, c in enumerate(RB): d.rectangle([round(x + i * b), y, round(x + (i + 1) * b) - 1, y + h - 1], fill=c)

def ring(d, cx, cy, r):
    for k, rr in enumerate((r, r - 12, r - 24)):
        a = int(255 * (.9 - k * .22)); t = 0.0
        while t < math.pi * 2:
            c = RB[int(((t / (math.pi * 2)) * 6 + k) % 6)]; col = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) + (a,)
            x = round((cx + math.cos(t) * rr) / 4) * 4; y = round((cy + math.sin(t) * rr) / 4) * 4
            d.rectangle([x, y, x + 3, y + 3], fill=col); t += .035

_card = {}
def card(i):
    if i in _card: return _card[i]
    p = PH[i]; r = rng(11 + i)
    im = Image.new('RGBA', (CW + 2 * M, CH + 2 * M), (0, 0, 0, 0))
    # glow: blurred rainbow frame
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); frame(ImageDraw.Draw(gl), M + X - 10, M + Y - 10, W + 20, H + 20, 16)
    gl = gl.filter(ImageFilter.GaussianBlur(16)); ga = np.array(gl).astype(np.float32); ga[..., 3] *= .85; im = Image.fromarray(ga.astype(np.uint8))
    d = ImageDraw.Draw(im); ox, oy = M, M
    frame(d, ox + X - 8, oy + Y - 8, W + 16, H + 16, 8)
    d.rectangle([ox + X, oy + Y, ox + SX - 1, oy + Y + H - 1], fill='#12151a'); d.rectangle([ox + SX, oy + Y, ox + SX + SW - 1, oy + Y + H - 1], fill='#12151a')
    for _ in range(46):
        c = RB[int(r() * 6)] if r() < .2 else (246, 247, 245, int(255 * (.08 + r() * .2)))
        x = ox + X + int(r() * W); y = oy + Y + int(r() * H); d.rectangle([x, y, x + 1, y + 1], fill=c)
    # punch holes + perforation
    for y in (oy + Y - 8, oy + Y + H + 8): d.ellipse([ox + SX - 18, y - 18, ox + SX + 18, y + 18], fill=(0, 0, 0, 0))
    for y in range(oy + Y + 28, oy + Y + H - 22, 22): d.rectangle([ox + SX - 2, y, ox + SX + 1, y + 11], fill='#3a4048')
    L, R = ox + X + 32, ox + SX - 30
    # header: new logo + BOARDING PASS
    lg = Image.open(S + 'src/logo2026.png').convert('RGBA'); a = np.array(lg)
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV); m = (hsv[..., 0] >= 128) & (hsv[..., 0] <= 165) & (hsv[..., 1] > 60); hsv[..., 0][m] = 112
    a[..., :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB); bb = Image.fromarray(a).getbbox(); lg = Image.fromarray(a).crop(bb)
    lg = lg.resize((210, int(lg.height * 210 / lg.width)), Image.LANCZOS); im.alpha_composite(lg, (L, oy + Y + 22))
    d.text((R, oy + Y + 46), 'BOARDING PASS', font=F(LBF, 22), fill='#ffe900', anchor='rs')
    d2 = ImageDraw.Draw(im, 'RGBA'); rbbar(d2, L, oy + Y + 72, R - L, 4)
    # route WLT -> RHC
    d.text((L - 4, oy + Y + 176), 'WLT', font=F(PXF, 96), fill='#f6f7f5', anchor='ls'); d.text((R, oy + Y + 176), 'RHC', font=F(PXF, 96), fill='#f6f7f5', anchor='rs')
    k = 0
    for x in range(ox + 330, ox + 560, 22): d.rectangle([x, oy + Y + 138, x + 11, oy + Y + 143], fill=RB[k % 6]); k += 1
    d.polygon([(ox + 566, oy + Y + 124), (ox + 592, oy + Y + 141), (ox + 566, oy + Y + 158)], fill='#f6f7f5')
    d.text((L, oy + Y + 206), 'THE WEIRDLIST', font=F(LBF, 17), fill='#a1a6ad', anchor='ls'); d.text((R, oy + Y + 206), 'ROBINHOOD CHAIN', font=F(LBF, 17), fill='#a1a6ad', anchor='rs')
    d.text((ox + 461, oy + Y + 116), 'THE CROSSING  GENESIS MINT', font=F(LBF, 17), fill='#a1a6ad', anchor='ms')
    # fields (no price anywhere)
    def field(lab, val, x, y, s, mw):
        d.text((x, y), lab, font=F(LBF, 17), fill='#ffe900', anchor='ls'); fs = s
        while d.textlength(val, font=F(PXF, fs)) > mw and fs > 20: fs -= 2
        d.text((x, y + (56 if s > 50 else 46)), val, font=F(PXF, fs), fill='#f6f7f5', anchor='ls')
    field('PASSENGER', 'A WEIRDO', L, oy + Y + 262, 42, 330); field('GATE', p['g'], ox + 470, oy + Y + 262, 64, 90)
    field('BOARDS', p['when'], L, oy + Y + 362, 40, 520)
    d.text((ox + 610, oy + Y + 262), 'STAMP', font=F(LBF, 17), fill='#ffe900', anchor='ls')
    for x in range(ox + 610, ox + 830, 14): d.rectangle([x, oy + Y + 276, x + 6, oy + Y + 278], fill='#3a4048'); d.rectangle([x, oy + Y + 392, x + 6, oy + Y + 394], fill='#3a4048')
    for y in range(oy + Y + 276, oy + Y + 395, 14): d.rectangle([ox + 610, y, ox + 612, y + 6], fill='#3a4048'); d.rectangle([ox + 828, y, ox + 830, y + 6], fill='#3a4048')
    d.text((L, oy + Y + 462), 'WEIRDCATS.XYZ   MINT ONLY ON THE OFFICIAL OPENSEA DROP', font=F(LBF, 16), fill='#a1a6ad', anchor='ls')
    # stub: barcode, seat, rainbow ring + Codex Pet, GATE n, handle
    cx = ox + SX + SW // 2; x = ox + SX + 34; r2 = rng(99 + i)
    while x < ox + SX + SW - 34:
        w = 2 + int(r2() * 3) * 2
        if r2() > .3: d.rectangle([x, oy + Y + 26, x + w - 1, oy + Y + 81], fill='#f6f7f5')
        x += w + 3
    d.text((cx, oy + Y + 110), 'SEAT: ANY BOX', font=F(LBF, 16), fill='#a1a6ad', anchor='ms')
    ring(d2, cx, oy + Y + 222, 104)
    d.text((cx, oy + Y + 404), 'GATE ' + p['g'], font=F(PXF, 72), fill='#f6f7f5', anchor='ms')
    d.text((cx, oy + Y + 452), '@weirdcats_nft', font=F(PXF, 26), fill='#00eadb', anchor='ms')
    out = np.array(im).astype(np.float32); bgr = out[..., 2::-1].copy()
    pet.draw(bgr, p['pet'], (0, 0), cx, oy + Y + 222 + 92, 0.9, glow=0, shadow=0)   # canon idle cell, crisp
    # keep pet pixels opaque where drawn over the stub
    out[..., :3] = bgr[..., ::-1]
    res = np.dstack([out[..., 2::-1] * 0 + bgr, out[..., 3]])
    _card[i] = res
    return res

SLOT = (720 + M, Y + 335 + M)     # centre of the STAMP slot, in card-layer px

_st = {}
def stamp(i):
    if i in _st: return _st[i]
    p = PH[i]; lines = p['lines']; size = 30 if len(lines) > 1 else (30 if len(lines[0]) > 5 else 36 if len(lines[0]) > 3 else 46)
    f = F(LBF, size); tw = max(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(l, font=f) for l in lines)
    u = max(4, round(size / 9)); lh = size * 1.05
    w = int(math.ceil((tw + u * 12) / u) * u); h = int(math.ceil((len(lines) * lh + u * 8) / u) * u)
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
    d.rectangle([0, 0, w - 1, h - 1], fill=255); d.rectangle([u * 2, u * 2, w - u * 2 - 1, h - u * 2 - 1], fill=0)
    d.rectangle([u * 3, u * 3, w - u * 3 - 1, h - u * 3 - 1], fill=255); d.rectangle([u * 4, u * 4, w - u * 4 - 1, h - u * 4 - 1], fill=0)
    for y in range(u * 2, h - u * 2, u * 3): d.rectangle([0, y, u - 1, y + u - 1], fill=0); d.rectangle([w - u, y, w - 1, y + u - 1], fill=0)
    for j, l in enumerate(lines): d.text((w / 2, h / 2 + (j - (len(lines) - 1) / 2) * lh), l, font=f, fill=255, anchor='mm')
    a = np.array(m).astype(np.float32); r = rng(7 + i)
    for _ in range(int(w * h / 700)):
        s = u if r() < .25 else u // 2; x = int(r() * w / s) * s; y = int(r() * h / s) * s; a[y:y + s, x:x + s] = 0
    a *= .94
    col = tuple(int(p['ink'][j:j + 2], 16) for j in (5, 3, 1))     # BGR
    lay = np.dstack([np.full((h, w, 3), col, np.float32), a])
    R = cv2.getRotationMatrix2D((w / 2, h / 2), 7, 1); c, s_ = abs(R[0, 0]), abs(R[0, 1]); nw, nh = int(w * c + h * s_) + 2, int(w * s_ + h * c) + 2
    R[0, 2] += nw / 2 - w / 2; R[1, 2] += nh / 2 - h / 2
    _st[i] = cv2.warpAffine(lay, R, (nw, nh), flags=cv2.INTER_NEAREST)
    return _st[i]

if __name__ == '__main__':
    for i in range(4):
        c = card(i).copy(); st = stamp(i); h, w = st.shape[:2]; x0, y0 = SLOT[0] - w // 2, SLOT[1] - h // 2
        a = st[..., 3:] / 255; c[y0:y0 + h, x0:x0 + w, :3] = c[y0:y0 + h, x0:x0 + w, :3] * (1 - a) + st[..., :3] * a
        c[y0:y0 + h, x0:x0 + w, 3:] = np.maximum(c[y0:y0 + h, x0:x0 + w, 3:], st[..., 3:])
        bg = np.full(c.shape[:2] + (3,), (15, 13, 12), np.float32); al = c[..., 3:] / 255
        cv2.imwrite(S + f'pass{i}.jpg', (bg * (1 - al) + c[..., :3] * al).astype(np.uint8))
