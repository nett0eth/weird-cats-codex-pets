import math, json, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

D = '/home/user/cv/'
FPS = 30; W, H = 1920, 1080; DUR = 41.0; N = int(DUR * FPS)
WHITE = (255, 255, 255); YEL = (0, 233, 255); RED = (90, 90, 255); GRN = (120, 230, 110)
CHAR = (15, 13, 12)                      # BGR of #0c0d0f
NAVY = (114, 72, 47)                     # BGR of #2F4872
EV = {'key': [], 'whoosh': [], 'boom': [], 'pop': [], 'thud': [], 'err': [], 'ok': [], 'hit': []}

# ---------------- text ----------------
def pfont(size):
    f = ImageFont.truetype(D + 'fonts/Pixelify.ttf', size)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
_tl = {}
def text_layer(txt, size, col=WHITE):
    k = (txt, size, col)
    if k not in _tl:
        f = pfont(size); bb = f.getbbox(txt); pad = int(size * .45)
        w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad; ow = max(3, size // 16)
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
        M = (np.array(m) > 127).astype(np.float32)
        O = cv2.dilate(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1))).astype(np.float32)
        halo = cv2.GaussianBlur(O, (0, 0), size * .16) * .55
        a = np.maximum(np.maximum(O, halo), M)
        rgb = np.zeros((h, w, 3), np.float32) + np.array(col, np.float32) * M[..., None]
        _tl[k] = np.dstack([rgb, a * 255])
    return _tl[k]

def paste(img, lay, cx, cy, sc=1.0, alpha=1.0, interp=cv2.INTER_LINEAR):
    if sc != 1.0:
        lay = cv2.resize(lay, (max(1, int(lay.shape[1] * sc)), max(1, int(lay.shape[0] * sc))), interpolation=interp)
    Hh, Ww = img.shape[:2]; h, w = lay.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(Ww, x0 + w), min(Hh, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = s[..., 3:4] / 255 * alpha
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + s[..., :3] * a

def slam(img, f, f0, f1, txt, cx, cy, size, col=WHITE, left=False, shake=20, fade=3):
    if not (f0 <= f < f1): return
    lay = text_layer(txt, size, col); u = (f - f0) / FPS
    sc = 1.0 + 0.7 * max(0, 1 - u / .1) ** 2 + .02 * u
    sh = (0.5 - np.random.default_rng(f * 7 + len(txt)).random(2)) * shake * max(0, 1 - u / .22)
    a = min(1, (f - f0 + 1) / 2) * min(1, (f1 - f) / fade)
    if left: cx = cx + lay.shape[1] / 2 - int(size * .45)
    paste(img, lay, cx + sh[0], cy + sh[1], sc, a)

def T(s): return int(round(s * FPS))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def eo(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def flash(img, f, f0, n=4, amt=.85, col=(255, 255, 255)):
    if f0 <= f < f0 + n:
        a = amt * (1 - (f - f0) / n); img[:] = img * (1 - a) + np.array(col, np.float32) * a

# ---------------- art ----------------
def rgba_np(im):
    a = np.array(im.convert('RGBA')).astype(np.float32); return np.dstack([a[..., 2::-1], a[..., 3]])
logo_im = Image.open(D + 'logo_new.png'); logo_im = logo_im.crop(logo_im.getchannel('A').getbbox())
LOGO = rgba_np(logo_im)
def logo_at(img, cx, cy, w, alpha=1.0):
    l = cv2.resize(LOGO, (w, int(w * LOGO.shape[0] / LOGO.shape[1])), interpolation=cv2.INTER_AREA); paste(img, l, cx, cy, 1, alpha)
_wm = None
def wm(img, alpha=1.0):
    global _wm
    if _wm is None:
        w = 330; l = cv2.resize(LOGO, (w, int(w * LOGO.shape[0] / LOGO.shape[1])), interpolation=cv2.INTER_AREA)
        a = cv2.GaussianBlur(cv2.dilate(l[..., 3], np.ones((5, 5), np.uint8)), (0, 0), 5)
        _wm = (l, np.dstack([np.zeros(l.shape[:2] + (3,), np.float32), np.clip(a * 1.6, 0, 255) * .75]))
    l, sh = _wm; cx, cy = 44 + l.shape[1] / 2, 44 + l.shape[0] / 2
    paste(img, sh, cx, cy + 3, 1, alpha); paste(img, l, cx, cy, 1, alpha)

# hero strip (9 head directions)
HERO = 270
strip = Image.open(D + f'strips/{HERO}.png').convert('RGBA')
SF = [strip.crop((k * 200, 0, k * 200 + 200, 200)) for k in range(9)]
_sf = {}
def strip_frame(k, size):
    if (k, size) not in _sf: _sf[(k, size)] = rgba_np(SF[k].resize((size, size), Image.NEAREST))
    return _sf[(k, size)]
def dir_frame(dx, dy, dead=90):
    if math.hypot(dx, dy) < dead: return 0
    a = math.degrees(math.atan2(dx, -dy)) % 360
    return 1 + int(round(a / 45)) % 8

# pets (Codex Pet atlases built by holder-toys/build_pet.py)
CW, CH_, FLOOR = 192, 208, 200
ROWLEN = {0: 7, 1: 8, 2: 8, 3: 4, 4: 5, 5: 8, 6: 6, 7: 6, 8: 6}
ATL = {}
def atlas(tid):
    if tid not in ATL: ATL[tid] = Image.open(D + f'pets/weird-cats-nft-{tid}.webp').convert('RGBA')
    return ATL[tid]
_cell = {}
def cell(tid, r, c, sc):
    k = (tid, r, c, sc)
    if k not in _cell:
        im = atlas(tid).crop((c * CW, r * CH_, c * CW + CW, r * CH_ + CH_))
        _cell[k] = rgba_np(im.resize((int(CW * sc), int(CH_ * sc)), Image.NEAREST))
    return _cell[k]
def pet_frame(tid, state, t, sc, look=None, fps=8):
    if state == 'look':
        d = look % 16; return cell(tid, 9 + d // 8, d % 8, sc)
    r = {'idle': 0, 'runR': 1, 'runL': 2, 'wave': 3, 'jump': 4, 'failed': 5, 'wait': 6, 'work': 7, 'review': 8}[state]
    return cell(tid, r, int(t * fps) % ROWLEN[r], sc)
def draw_pet(img, tid, state, t, sc, fx, fy, look=None, shadow=True, alpha=1.0, airborne=0):
    if shadow:
        sw = int(CW * sc * .36 * max(.4, 1 - airborne / 600)); sh = max(4, int(sw * .13))
        ov = img.copy(); cv2.ellipse(ov, (int(fx), int(fy)), (sw, sh), 0, 0, 360, (5, 5, 6), -1, cv2.LINE_AA)
        img[:] = img * (1 - .55 * alpha) + ov * .55 * alpha
    lay = pet_frame(tid, state, t, sc, look)
    paste(img, lay, fx, fy - airborne - FLOOR * sc + CH_ * sc / 2, 1, alpha)
def look_dir(dx, dy):
    a = math.degrees(math.atan2(dx, -dy)) % 360; return int(round(a / 22.5)) % 16

# pixel cursor
CUR = ["X           ", "XX          ", "XWX         ", "XWWX        ", "XWWWX       ", "XWWWWX      ", "XWWWWWX     ",
       "XWWWWWWX    ", "XWWWWWWWX   ", "XWWWWWWWWX  ", "XWWWWWXXXXX ", "XWWXWWX     ", "XWX XWWX    ", "XX  XWWX    ",
       "X    XWWX   ", "     XWWX   ", "      XX    "]
def cursor_layer(px=5):
    h, w = len(CUR), len(CUR[0]); a = np.zeros((h * px, w * px, 4), np.float32)
    for y, r in enumerate(CUR):
        for x, ch in enumerate(r):
            if ch == 'X': a[y*px:(y+1)*px, x*px:(x+1)*px] = (10, 10, 10, 255)
            if ch == 'W': a[y*px:(y+1)*px, x*px:(x+1)*px] = (255, 255, 255, 255)
    return a
CURL = cursor_layer(5)
def draw_cursor(img, x, y, sc=1.0):
    paste(img, CURL, x + CURL.shape[1] * sc / 2, y + CURL.shape[0] * sc / 2, sc, 1, cv2.INTER_NEAREST)

# ---------------- backgrounds ----------------
def desk_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * .62) / W) ** 2 + ((yy - H * .45) / H) ** 2)
    g = np.clip(1 - d * 1.3, 0, 1)[..., None]
    img = np.zeros((H, W, 3), np.float32) + np.array(CHAR, np.float32)
    img = img * (1 - g * .9) + np.array((40, 28, 18), np.float32) * g * .9
    for y in range(30, H, 48):                           # faint dot grid
        for x in range(30, W, 48): cv2.circle(img, (x, y), 1, (52, 44, 38), -1)
    return img
DESK = desk_bg()

# terminal window
WX0, WY0, WX1, WY1 = 70, 210, 1250, 1000
MONO = ImageFont.truetype(D + 'fonts/JetBrainsMono.ttf', 34)
try: MONO.set_variation_by_name('Medium')
except Exception: pass
MONOB = ImageFont.truetype(D + 'fonts/JetBrainsMono.ttf', 34)
try: MONOB.set_variation_by_name('ExtraBold')
except Exception: pass
SG = ImageFont.truetype(D + 'fonts/SpaceGrotesk.ttf', 24)
try: SG.set_variation_by_name('Medium')
except Exception: pass
C_TXT = (220, 222, 228); C_DIM = (120, 126, 140); C_RED = (255, 95, 95); C_GRN = (110, 230, 130); C_YEL = (255, 214, 64); C_CY = (110, 205, 235)
PROMPT = "❯ fix the mint button on mobile"
P0, P1 = 4.6, 5.9
LINES = [  # (time, text, color, bold)
    (6.9, "• editing MintButton.tsx   +12 -4", C_TXT, False),
    (7.3, "  - <button onClick={mint}>", C_RED, False),
    (7.6, "  + <button onClick={mint} className=\"tap\">", C_GRN, False),
    (8.3, "• running tests", C_TXT, False),
    (10.0, "× 3 tests failed", C_RED, True),
    (10.35, "  expected: button is clickable", C_DIM, False),
    (10.7, "  received: a cat is sitting on it", C_YEL, False),
    (13.0, "• thinking", C_TXT, False),
    (14.0, "• asking the cat to move", C_DIM, False),
    (15.5, "✓ 24 tests passed", C_GRN, True),
    (16.0, "✓ mint button fixed", C_GRN, False),
    (16.5, "  the cat did not move. it is fine.", C_DIM, False),
]
SPIN = "|/-\\"
def window_layer(t):
    w, h = WX1 - WX0, WY1 - WY0
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((20, 20, 20 + w, 20 + h), 18, fill=(20, 22, 27, 255), outline=(52, 58, 70, 255), width=2)
    dr.rounded_rectangle((21, 21, 19 + w, 76), 17, fill=(28, 31, 38, 255))
    dr.rectangle((21, 60, 19 + w, 76), fill=(28, 31, 38, 255))
    for k, c in enumerate([(236, 95, 90), (240, 190, 70), (90, 200, 100)]):
        dr.ellipse((46 + k * 32, 40, 64 + k * 32, 58), fill=c + (255,))
    dr.text((20 + w / 2, 49), "Codex  ·  ~/mint-site", font=SG, fill=(150, 156, 170, 255), anchor='mm')
    x0, y = 50, 96; LH = 50
    if t >= P0 - .3:
        n = int(len(PROMPT) * min(1, max(0, (t - P0) / (P1 - P0))))
        s = PROMPT[:n]; dr.text((x0, y), s, font=MONOB, fill=(255, 255, 255, 255))
        if t < P1 + .3 and int(t * 4) % 2 == 0:
            cw = dr.textlength(s, font=MONOB); dr.rectangle((x0 + cw + 3, y + 4, x0 + cw + 20, y + 42), fill=(255, 255, 255, 255))
    y += LH * 1.4
    for k, (t0, s, c, b) in enumerate(LINES):
        if t < t0: break
        nxt = LINES[k + 1][0] if k + 1 < len(LINES) else 99
        if s.startswith("• running tests") or s.startswith("• thinking"):
            if t < nxt: s = s + " " + SPIN[int(t * 12) % len(SPIN)] + " " + "." * (int(t * 3) % 4)
            else: s = s + " ..."
        u = min(1, (t - t0) / .12)
        xx = x0 + (1 - u) * 20
        if s.startswith('✓'):
            s = '  ' + s[1:]; cc = c + (int(255 * u),)
            dr.line([(xx + 2, y + 24), (xx + 9, y + 32), (xx + 22, y + 12)], fill=cc, width=5)
        dr.text((xx, y), s, font=MONOB if b else MONO, fill=c + (int(255 * u),))
        y += LH
    return rgba_np(im), (WX0 + w / 2, WY0 + h / 2)
def draw_window(img, t, dx=0, dy=0):
    # drop shadow
    ov = img.copy(); cv2.rectangle(ov, (WX0 + 10, WY0 + 24), (WX1 + 10, WY1 + 24), (0, 0, 0), -1)
    ov = cv2.GaussianBlur(ov, (0, 0), 18); img[:] = img * .45 + ov * .55 if False else img
    lay, (cx, cy) = window_layer(t)
    paste(img, lay, cx + dx, cy + dy)

FLOORY = 1000
PET_X = 1590; PS = 3.4

# ---------------- frames ----------------
def hook(f):
    t = f / FPS
    img = np.zeros((H, W, 3), np.float32) + np.array(NAVY, np.float32)
    # subtle pixel noise/vignette
    yy = np.linspace(-1, 1, H)[:, None]; img *= (1 - .25 * yy ** 2)[..., None]
    CX, CY, S = 1340, 560, 920
    # cursor path
    if t < 2.0:
        pts = [(0, 1820, 1040), (.5, 1700, 860), (1.0, 1060, 180), (1.5, 1000, 950), (2.0, 1820, 400)]
    else:
        a = (t - 2.0) * 2 * math.pi / 1.1
        pts = None; mx, my = CX + 520 * math.cos(a), CY + 380 * math.sin(a)
    if pts:
        for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
            if t0 <= t <= t1: u = ease((t - t0) / (t1 - t0)); mx, my = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    k = dir_frame(mx - CX, my - (CY - 120))
    bump = 1 + .03 * max(0, 1 - ((f - T(2.0)) / 5)) if f >= T(2.0) else 1
    lay = strip_frame(k, S)
    if t > 3.45:                               # punch-in zoom to the cut
        u = (t - 3.45) / .55; bump = 1 + 1.6 * u ** 2
    paste(img, lay, CX, CY, bump, 1, cv2.INTER_NEAREST)
    if t < 3.45: draw_cursor(img, mx, my, 1.0)
    if f < T(2.0):
        slam(img, f, T(.15), T(2.0), 'THIS IS', 110, 400, 150, left=True)
        slam(img, f, T(.6), T(2.0), 'AN NFT.', 110, 570, 150, left=True, shake=30)
    else:
        slam(img, f, T(2.0), T(3.6), 'NOW IT\'S A', 110, 400, 150, left=True)
        slam(img, f, T(2.35), T(3.6), 'CODEX PET.', 110, 570, 150, YEL, left=True, shake=34)
    flash(img, f, T(2.0), 5, .8)
    if t > 3.75: a = (t - 3.75) / .25; img[:] = img * (1 - a) + 255 * a
    wm(img)
    return img

STATE = [(4.0, 'drop'), (4.5, 'look'), (6.0, 'work'), (10.0, 'failed'), (13.0, 'wait'), (15.5, 'review'),
         (17.6, 'jump'), (19.0, 'wave'), (20.0, 'runR'), (99, None)]
def term(f):
    t = f / FPS
    img = DESK.copy()
    sx = sy = 0
    if T(10.0) <= f < T(10.0) + 9:                       # error shake
        r = np.random.default_rng(f).random(2) - .5; k = 1 - (f - T(10.0)) / 9; sx, sy = r[0] * 34 * k, r[1] * 24 * k
    cv2.line(img, (WX1 + 20, FLOORY + 2), (W, FLOORY + 2), (52, 48, 44), 3)
    draw_window(img, t, sx, sy)
    st = [s for (t0, s) in STATE if t0 <= t][-1]; ts = [t0 for (t0, s) in STATE if t0 <= t][-1]
    x, air = PET_X, 0
    if st == 'drop':
        u = (t - 4.0) / .4; air = 760 * (1 - u) ** 2; draw_pet(img, HERO, 'jump', 0, PS, x, FLOORY, airborne=air)
    elif st == 'look':
        # looks at the caret while the prompt is typed, then at the cursor
        n = len(PROMPT) * min(1, max(0, (t - P0) / (P1 - P0)))
        tx, ty = WX0 + 50 + n * 20.4, WY0 + 120
        d = look_dir(tx - x, ty - (FLOORY - 330))
        draw_pet(img, HERO, 'look', 0, PS, x, FLOORY, look=d)
    elif st == 'runR':
        u = (t - 20.0); x = PET_X + 900 * u ** 1.4
        draw_pet(img, HERO, 'runR', t, PS, x, FLOORY)
    elif st == 'jump':
        draw_pet(img, HERO, 'jump', t - ts, PS, x, FLOORY, shadow=True)
    else:
        fps = 6 if st in ('work', 'wait', 'review') else 8
        draw_pet(img, HERO, {'failed': 'failed', 'wait': 'wait', 'review': 'review', 'work': 'work', 'wave': 'wave'}[st], (t - ts), PS, x, FLOORY)
    if 4.5 <= t < 20.0:
        paste(img, text_layer('CODEX PET', 40, YEL), PET_X, FLOORY + 40)
    # titles (right column)
    TX = 1590
    slam(img, f, T(4.5), T(5.95), 'NOW IT LIVES', TX, 190, 78)
    slam(img, f, T(4.8), T(5.95), 'IN YOUR CODEX.', TX, 300, 70, YEL)
    slam(img, f, T(6.0), T(9.95), 'IT WORKS', TX, 190, 92)
    slam(img, f, T(6.3), T(9.95), 'WHEN YOU WORK.', TX, 300, 80, YEL)
    slam(img, f, T(13.0), T(15.45), 'IT WAITS.', TX, 190, 92)
    slam(img, f, T(13.6), T(15.45), 'JUDGING YOU.', TX, 300, 84, YEL)
    slam(img, f, T(15.5), T(19.0), 'IT CHEERS', TX, 190, 92)
    slam(img, f, T(15.8), T(19.0), 'YOUR GREEN TESTS.', TX, 300, 66, YEL)
    slam(img, f, T(19.0), T(20.6), 'BRB. SHIPPING.', TX, 240, 78, YEL)
    if 10.0 <= t < 13.0:                                  # joke zoom on the error lines
        a = eo((t - 10.05) / .35) * (1 - ease((t - 12.55) / .4)); z = 1 + .95 * a
        Px, Py, Tx, Ty = 470, 620, W / 2, H / 2 - 120
        px, py = Px + a * (Tx - Px), Py + a * (Ty - Py)
        M = np.float32([[z, 0, px - z * Px], [0, z, py - z * Py]])
        img[:] = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        slam(img, f, T(10.35), T(12.6), 'WHY DID THE TESTS FAIL?', W / 2, 840, 92, shake=30)
        slam(img, f, T(11.2), T(12.6), 'A CAT IS SITTING ON THE BUTTON.', W / 2, 965, 80, YEL, shake=40)
    flash(img, f, T(4.0), 5, .9)
    flash(img, f, T(10.0), 6, .45, (40, 40, 255))
    flash(img, f, T(15.5), 6, .4, (110, 230, 120))
    wm(img)
    if t > 20.75: a = (t - 20.75) / .25; img[:] = img * (1 - a) + np.array(CHAR, np.float32) * a
    return img

CAST = [(45, 'work'), (94, 'review'), (152, 'jump'), (303, 'failed'), (333, 'wait'), (89, 'wave'), (177, 'idle')]
def montage(f):
    t = f / FPS; img = DESK.copy(); FY = 940; MS = 1.95
    cv2.line(img, (0, FY + 2), (W, FY + 2), (52, 48, 44), 3)
    for k, (tid, st) in enumerate(CAST):
        t0 = 21.0 + k * .25; x = 190 + k * 257
        if t < t0: continue
        air = 0
        if t < t0 + .3: air = 700 * (1 - (t - t0) / .3) ** 2
        if t >= 24.0:
            u = t - 24.0 - (len(CAST) - 1 - k) * .08
            if u > 0: x += 1100 * u ** 1.5
            draw_pet(img, tid, 'runR' if u > 0 else st, t, MS, x, FY, airborne=air)
        else:
            draw_pet(img, tid, 'jump' if air > 0 else st, t - t0, MS, x, FY, airborne=air)
    slam(img, f, T(21.2), T(23.95), 'EVERY REVEALED CAT', W / 2, 190, 104)
    slam(img, f, T(22.0), T(23.95), 'GETS ITS OWN CODEX PET.', W / 2, 330, 92, YEL, shake=30)
    slam(img, f, T(24.0), T(26.0), 'ONE NFT.', W / 2, 190, 120)
    slam(img, f, T(24.5), T(26.0), 'ONE CODING BUDDY.', W / 2, 340, 110, YEL, shake=30)
    flash(img, f, T(21.0), 4, .5)
    flash(img, f, T(24.0), 4, .5)
    wm(img)
    return img

def outro(f):
    t = f / FPS
    if t < 28.5:
        img = np.zeros((H, W, 3), np.float32) + np.array(NAVY, np.float32)
        yy = np.linspace(-1, 1, H)[:, None]; img *= (1 - .25 * yy ** 2)[..., None]
        FY = 1020
        draw_pet(img, HERO, 'wave' if t < 27.4 else 'jump', t - 26.0, 3.3, W / 2, FY)
        slam(img, f, T(26.0), T(28.5), 'YOUR NFT.', W / 2, 150, 120)
        slam(img, f, T(26.35), T(28.5), 'YOUR CODEX PET.', W / 2, 290, 120, YEL, shake=34)
        flash(img, f, T(26.0), 5, .8)
        wm(img)
        return img
    img = np.zeros((H, W, 3), np.float32) + np.array(CHAR, np.float32)
    u = eo((t - 28.5) / .35)
    l = cv2.resize(LOGO, (int(1150 * (1.25 - .25 * u)), int(1150 * (1.25 - .25 * u) * LOGO.shape[0] / LOGO.shape[1])), interpolation=cv2.INTER_AREA)
    paste(img, l, W / 2, 470, 1, u)
    slam(img, f, T(29.0), 10 ** 6, 'WEIRDCATS.XYZ', W / 2, 820, 96, WHITE, fade=1)
    slam(img, f, T(29.5), 10 ** 6, 'CODEX PETS FOR HOLDERS. SOON.', W / 2, 935, 56, YEL, fade=1)
    flash(img, f, T(28.5), 4, .7)
    if t > 31.3: a = min(1, (t - 31.3) / .7) * 0; img *= (1 - a)
    return img


IMG270 = Image.open(D + 'images/270.png').convert('RGB')
SG36 = ImageFont.truetype(D + 'fonts/SpaceGrotesk.ttf', 36)
try: SG36.set_variation_by_name('Bold')
except Exception: pass
SG28 = ImageFont.truetype(D + 'fonts/SpaceGrotesk.ttf', 28)
try: SG28.set_variation_by_name('Medium')
except Exception: pass
BX0, BY0, BW, BH = 360, 330, 1200, 640
def browser_layer(t, step):
    im = Image.new('RGBA', (BW + 40, BH + 40), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((20, 20, 20 + BW, 20 + BH), 18, fill=(20, 22, 27, 255), outline=(52, 58, 70, 255), width=2)
    dr.rounded_rectangle((21, 21, 19 + BW, 84), 17, fill=(28, 31, 38, 255)); dr.rectangle((21, 66, 19 + BW, 84), fill=(28, 31, 38, 255))
    for k, c in enumerate([(236, 95, 90), (240, 190, 70), (90, 200, 100)]): dr.ellipse((46 + k * 32, 44, 64 + k * 32, 62), fill=c + (255,))
    dr.rounded_rectangle((170, 36, 760, 70), 17, fill=(14, 15, 18, 255)); dr.text((192, 53), 'weirdcats.xyz/make', font=SG28, fill=(200, 204, 214, 255), anchor='lm')
    # tabs
    x = 60
    for name in ['GIF Maker', 'PFP Maker', 'Codex Pet']:
        w = dr.textlength(name, font=SG28) + 44; on = name == 'Codex Pet'
        dr.rounded_rectangle((x, 112, x + w, 160), 24, fill=(255, 233, 0, 255) if on else (32, 35, 42, 255))
        dr.text((x + w / 2, 136), name, font=SG28, fill=(12, 13, 15, 255) if on else (170, 175, 186, 255), anchor='mm'); x += w + 14
    # token card
    if step >= 1 and (step > 1 or t >= 22.75):
        tk = IMG270.resize((330, 330), Image.NEAREST); im.paste(tk, (80, 200))
        dr.text((80, 552), 'Weird Cat #270', font=SG36, fill=(240, 240, 240, 255))
        dr.text((80, 600), 'in your wallet', font=SG28, fill=(140, 146, 160, 255))
    # button
    bx0, by0, bx1, by1 = 520, 470, 1180, 560
    if step == 1:
        if t < 22.75: label, col, tc = 'Connect wallet', (255, 233, 0), (12, 13, 15)
        else: label, col, tc = '0x7a3...f20  ·  1 cat', (40, 44, 52), (230, 230, 230)
        if t < 22.75: bx0, by0, bx1, by1 = 370, 330, 870, 430
    else:
        if t < 25.3: label, col, tc = 'Download Codex Pet (.zip)', (255, 233, 0), (12, 13, 15)
        else: label, col, tc = 'Downloaded', (90, 200, 110), (12, 13, 15)
    press = 1 if (step == 1 and 22.6 <= t < 22.75) or (step == 2 and 25.15 <= t < 25.3) else 0
    dr.rounded_rectangle((bx0 + press * 4, by0 + press * 4, bx1 - press * 4, by1 - press * 4), 16, fill=col + (255,))
    dr.text(((bx0 + bx1) / 2, (by0 + by1) / 2), label, font=SG36, fill=tc + (255,), anchor='mm')
    return rgba_np(im), (bx0, by0, bx1, by1)

TW = (160, 470, 1560, 1010)
def term2_layer(t):
    x0, y0, x1, y1 = TW; w, h = x1 - x0, y1 - y0
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((20, 20, 20 + w, 20 + h), 18, fill=(20, 22, 27, 255), outline=(52, 58, 70, 255), width=2)
    dr.rounded_rectangle((21, 21, 19 + w, 76), 17, fill=(28, 31, 38, 255)); dr.rectangle((21, 60, 19 + w, 76), fill=(28, 31, 38, 255))
    for k, c in enumerate([(236, 95, 90), (240, 190, 70), (90, 200, 100)]): dr.ellipse((46 + k * 32, 40, 64 + k * 32, 58), fill=c + (255,))
    dr.text((20 + w / 2, 49), 'Terminal', font=SG, fill=(150, 156, 170, 255), anchor='mm')
    cmd = '$ unzip weird-cats-nft-270.zip -d ~/.codex/pets/'
    n = int(len(cmd) * min(1, max(0, (t - 26.45) / .8)))
    dr.text((50, 110), cmd[:n], font=MONOB, fill=(255, 255, 255, 255))
    if t >= 27.1:
        dr.line([(52, 184), (59, 192), (72, 172)], fill=C_GRN + (255,), width=5)
        dr.text((86, 160), 'Codex > Settings > Pets > Refresh', font=MONO, fill=C_GRN + (255,))
    return rgba_np(im)

def howto(f):
    t = f / FPS; img = DESK.copy()
    step = 1 if t < 24.0 else 2 if t < 26.4 else 3
    slam(img, f, T(21.0), T(29.0), 'HOLDERS', 110, 175, 56, (170, 175, 186), left=True, fade=1, shake=0)
    if step == 3:
        lay = term2_layer(t); x0, y0, x1, y1 = TW
        paste(img, lay, (x0 + x1) / 2, (y0 + y1) / 2)
        if t >= 27.2:                                     # pet lands on top of the terminal
            u = (t - 27.2) / .3; air = 500 * (1 - min(1, u)) ** 2
            draw_pet(img, HERO, 'jump' if u < 1 else 'wave', t - 27.9, 1.9, 1470, y0 + 22, airborne=air)
        slam(img, f, T(26.4), T(29.0), 'SWITCH IT ON IN CODEX.', 110, 275, 84, YEL, left=True)
    else:
        lay, (bx0, by0, bx1, by1) = browser_layer(t, step)
        paste(img, lay, BX0 + BW / 2, BY0 + BH / 2)
        if step == 2:
            draw_pet(img, HERO, 'idle', t, 1.45, BX0 + 20 + 850, BY0 + 20 + 440, shadow=False)
            if t >= 25.3:                                   # zip file flies down
                u = min(1, (t - 25.3) / .5); zx, zy = BX0 + 20 + 850 + 420 * eo(u), BY0 + 300 + 560 * eo(u)
                cv2.rectangle(img, (int(zx - 34), int(zy - 42)), (int(zx + 34), int(zy + 42)), (60, 230, 255), -1)
                paste(img, text_layer('.ZIP', 26, (15, 13, 12)), zx, zy)
        # cursor to the button and click
        cx_, cy_ = BX0 + 20 + (bx0 + bx1) / 2 + 60, BY0 + 20 + (by0 + by1) / 2 + 10
        tc = 22.6 if step == 1 else 25.15; ts = 21.4 if step == 1 else 24.1
        u = ease((t - ts) / (tc - ts)); mx, my = 1800 + (cx_ - 1800) * u, 1060 + (cy_ - 1060) * u
        draw_cursor(img, mx, my, 1.0)
        if step == 1: slam(img, f, T(21.2), T(24.0), '1  CONNECT YOUR WALLET.', 110, 275, 88, left=True)
        else: slam(img, f, T(24.0), T(26.4), '2  DOWNLOAD YOUR CODEX PET.', 110, 275, 88, left=True)
    flash(img, f, T(21.0), 4, .5); flash(img, f, T(24.0), 3, .35); flash(img, f, T(26.4), 3, .35)
    wm(img)
    if t > 99: a = (t - 28.75) / .25; img[:] = img * (1 - a) + np.array(CHAR, np.float32) * a
    return img

CAPD = '/home/user/hs/cap/'
CAPLOG = {n: json.load(open(CAPD + n + '/log.json')) for n in ['district', 'plush']}
_capc = {}
def capframe(n, ms):
    fr = CAPLOG[n]['frames']; i = fr[0][0]
    for k, tt in fr:
        if tt <= ms: i = k
        else: break
    key = (n, i)
    if key not in _capc:
        if len(_capc) > 6: _capc.pop(next(iter(_capc)))
        _capc[key] = cv2.imread(f'{CAPD}{n}/{i:05d}.jpg').astype(np.float32)
    return _capc[key]
def capcursor(n, ms):
    cl = CAPLOG[n]['clicks']; prev = None
    for k, (tt, x, y) in enumerate(cl):
        t0 = tt - 450
        if ms < t0: 
            if prev is None: return None
            return prev
        if ms < tt:
            px, py = prev if prev else (x + 300, y + 260)
            u = ease((ms - t0) / 450); return (px + (x - px) * u, py + (y - py) * u)
        prev = (x, y)
    return prev
def camview(src, cx, cy, z, sw):
    """crop a source frame (width sw) around (cx,cy) at zoom z (relative to fitting sw into 1920)."""
    h, w = src.shape[:2]; base = W / w; zz = base * z
    vw, vh = W / zz, H / zz
    cx = min(max(cx, vw / 2), w - vw / 2); cy = min(max(cy, vh / 2), h - vh / 2)
    M = np.float32([[zz, 0, -(cx - vw / 2) * zz], [0, zz, -(cy - vh / 2) * zz]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR), (cx, cy, zz, vw, vh)
def cur_on(img, pos, view):
    if pos is None: return
    cx, cy, zz, vw, vh = view
    x = (pos[0] - (cx - vw / 2)) * zz; y = (pos[1] - (cy - vh / 2)) * zz
    draw_cursor(img, x, y, 1.1)
GRAD = np.clip((np.arange(H) - 700) / 380, 0, 1)[:, None, None].astype(np.float32) ** 1.4 * .78
def shade(img): img *= (1 - GRAD)
def holder(f):
    t = f / FPS; ms = 1000 + (t - 21.0) * 1000          # cap 1.0 s -> 4.6 s
    src = capframe('district', ms)
    u = ease((t - 21.0) / .6); z = 1 + .75 * u
    img, view = camview(src, 960, 540 - 110 * u, z, 1920)
    cur_on(img, capcursor('district', ms), view); shade(img)
    slam(img, f, T(21.1), T(22.8), 'HOLDERS: PICK YOUR CAT.', W / 2, 980, 88, shake=24)
    slam(img, f, T(22.8), T(24.6), 'DOWNLOAD ITS CODEX PET.', W / 2, 980, 88, YEL, shake=24)
    flash(img, f, T(21.0), 4, .5)
    wm(img)
    return img
def district(f):
    t = f / FPS; ms = 5600 + (t - 26.6) * 1000
    src = capframe('district', ms)
    u = ease((t - 26.6) / 1.2); z = 1.7 + .6 * u
    img, view = camview(src, 850, 500, z, 1920)
    cur_on(img, capcursor('district', ms), view); shade(img)
    slam(img, f, T(26.7), T(30.6), 'WALK THE DISTRICT', W / 2, 860, 96, fade=2)
    slam(img, f, T(27.1), T(30.6), 'AS YOUR OWN CAT.', W / 2, 975, 96, YEL, fade=2, shake=24)
    flash(img, f, T(26.6), 4, .5)
    wm(img)
    return img
def plush(f):
    t = f / FPS; ms = 8000 + (t - 30.6) * 1400
    src = capframe('plush', ms)
    u = ease((t - 30.6) / 1.0); z = 1.45 + .25 * u
    img, view = camview(src, 800, 225, z, 1280)
    cur_on(img, capcursor('plush', ms), view); shade(img)
    slam(img, f, T(30.7), T(35.0), 'THEN MAKE IT', W / 2, 860, 96, fade=2)
    slam(img, f, T(31.1), T(35.0), 'A PLUSH.', W / 2, 975, 110, YEL, fade=2, shake=30)
    flash(img, f, T(30.6), 4, .5)
    wm(img)
    return img

def frame(f):
    t = f / FPS
    if t < 4.0: return hook(f)
    if t < 21.0: return term(f)
    if t < 24.6: return holder(f)
    if t < 26.6: return howto(f + T(1.8))
    if t < 30.6: return district(f)
    if t < 35.0: return plush(f)
    img = outro(f - T(9))
    if t > 40.3: img *= (1 - min(1, (t - 40.3) / .7))
    return img

# events for audio
for i in range(len(PROMPT)):
    EV['key'].append(P0 + (P1 - P0) * i / len(PROMPT))
for tt in [6.9, 7.3, 7.6, 8.3, 13.0, 14.0, 16.0, 16.5]: EV['key'].append(tt)
EV['boom'] += [2.0, 35.0]; EV['thud'] += [4.4, 25.7]; EV['err'] += [10.0]; EV['ok'] += [15.5, 25.3, 33.0]
EV['whoosh'] += [3.95, 20.95, 24.55, 26.55, 30.55, 37.5]
EV['key'] += [24.6 + i * .02 for i in range(48)]
EV['hit'] += [21.0, 26.6, 30.6, 37.5]
json.dump(EV, open(D + 'events4.json', 'w'))

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    if mode == 'stills':
        for s in map(float, sys.argv[2:]):
            cv2.imwrite(f'/tmp/st_{s:05.2f}.jpg', np.clip(frame(T(s)), 0, 255).astype(np.uint8))
    else:
        out = sys.argv[2]
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', D + 'audio4.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for f in range(N):
            p.stdin.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
