# film5.py : v5. Weirdos move (head + eyes rig), cats keep their RGB aura, Weirdo and cat share a ledge and react to each other.
import sys, math
import numpy as np, cv2
import pet; pet.AURA = True
import film, film4, weirdo
from film4 import *
from film4 import put, gpos, GRID, PICKS, CAST, LINE, SHOP, _r0, rain
clip1 = lambda v: max(-1.0, min(1.0, v))
def ramp(v, a, b, d=.14):          # 0 -> 1 at a, back to 0 at b
    return max(0.0, min(1.0, (v - a) / d)) * max(0.0, min(1.0, (b - v) / d))

def ledge(img, y):
    img[y:] = (34, 44, 66); img[y:y + 12] = (62, 84, 122); img[y + 12:y + 20] = (12, 14, 20)
    for x in range(140, W, 330): img[y + 20:, x:x + 6] = (18, 24, 36)
    img[y + 20:] *= np.linspace(1, .55, H - y - 20, dtype=np.float32)[:, None, None]

def sh_weirdos(t):
    a = T['weirdos']; d = 1.8; i = min(3, int((t - a) / d)); b = a + i * d; v = t - b
    name, rm, n, side = CAST[i]; s = 1 if side == 0 else -1          # cat sits on the other side
    img = room(rm, W, H, .5, .62, 1.12 + .04 * v / d) * .5
    LY = H - 150; wx = W * (.5 - .2 * s); k = max(0, 1 - v / .16)
    lk = ramp(v, .62, 1.3)                                            # the Weirdo only turns after the cat did, and comes back after the cat
    put(img, weirdo.get(name, v, s * lk, .5 * lk, 900), wx, H - 40 + 500 * k * k)
    ledge(img, LY)
    px = W * (.5 + .23 * s); py = LY + 16; sc = 3.3
    key = 'x%d' % i; hx, hy = wx, H * .40
    if key not in HEADS: HEADS[key] = Head(n, lambda tt: ((hx, hy) if b + .42 <= tt < b + 1.08 else None), b - 1.0, lag=0, step=1 / 12, start=8)
    rc = HEADS[key].cell(t, px, py - 120 * sc)
    if rc == pet.FRONT: rc = idle(t, i * .3)
    pet.draw(img, n, rc, px, py, sc, glow=0.0, shadow=.75)
    return img

def sh_lineup(t):
    a = T['lineup']; img = np.zeros((H, W, 3), np.float32) + np.array([38, 19, 11], np.float32)
    cp = path_pts([(a + .5, -60, 520), (a + 1.5, W + 60, 600)])
    c = cp(t) if a + .5 <= t <= a + 1.5 else None
    order = [2, 1, 3, 0, 4]
    for j in [0, 4, 1, 3, 2]:
        t0 = a + .1 * order.index(j)
        if t < t0: continue
        k = max(0, 1 - (t - t0) / .14); hp = 540 if j != 2 else 640; x = W * (.5 + (j - 2) * .19)
        cc = cp(t - .07) if a + .57 <= t <= a + 1.57 else None        # heads follow the cursor, a beat late
        lx = clip1((cc[0] - x) / 420) if cc else 0; ly = .5 if cc else 0
        put(img, weirdo.get(LINE[j], t - a + j * .1, lx, ly, hp), x, H + 20 + 400 * k * k)
    if c: cursor(img, c[0], c[1], 8)
    return punch(img, 1 + .03 * (t - a) / 2.4, .5, .6)

def sh_pick(t):
    a = T['pick']; img = np.zeros((H, W, 3), np.float32) + CHAR; s = 380
    npk = min(8, int((t - a) / .15) + 1)
    pts = [(a - .15, W / 2, H / 2)] + [(a + .15 * i, gpos(j)[0] + s * .55, gpos(j)[1] + s * .6) for i, j in enumerate(PICKS)]
    c = path_pts(pts + [(a + 2.4, pts[-1][1], pts[-1][2])])(t)
    for j, nm in enumerate(GRID):
        x, y = gpos(j); picked = j in PICKS[:npk]
        lx = clip1((c[0] - x - s / 2) / 500); ly = clip1((c[1] - y - s / 2) / 400)
        tl = weirdo.get(nm, t, lx, max(0, ly), s, cut=False)
        img[y:y + s, x:x + s] = tl * (1.0 if picked else .38)
        if picked: cv2.rectangle(img, (x - 6, y - 6), (x + s + 5, y + s + 5), YEL, 12)
    cursor(img, c[0], c[1], 8)
    return img

def weirdo_view(t):
    """the cat's monitor: it browses Weirdos; each one watches the cat's cursor; it stops on one."""
    a, w0 = T['desk'], T['who']
    i = min(2, int((t - a) / .8)); t0 = a + i * .8
    img = np.zeros((850, 820, 3), np.float32) + np.array([38, 19, 11], np.float32)
    if t < w0: cx = 410 + 250 * math.sin((t - a) * math.pi / .8 + .4); cy = 720 - 40 * abs(math.sin((t - a) * math.pi / .8))
    else:
        u = ease((t - w0) / .7); cx = lerp(410 + 250 * math.sin(2.4 * math.pi / .8 + .4), 560, u); cy = lerp(720, 600, u)
        cx += 0 if t < w0 + 1.2 else 170 * math.sin((t - w0 - 1.2) * 2.2)      # the cat plays: the cursor drifts, the Weirdo follows
    k = max(0, 1 - (t - t0) / .12)
    tl = weirdo.get(SHOP[i], t, clip1((cx - 410) / 260), .6, 760, cut=False)
    x = int(30 + 500 * k * k); ww = min(760, 820 - x)
    img[45:805, x:x + ww] = tl[:, :ww]
    if t > w0 + .8: cv2.rectangle(img, (22, 37), (798, 813), YEL, 18)
    cursor(img, cx, cy, 9)
    return img, (cx - 410) / 290

film.human_view = weirdo_view
film.FN.update(weirdos=sh_weirdos, lineup=sh_lineup, pick=sh_pick)
def render(t):
    img = _r0(t)
    if t < 4.8: rain(img, t)
    return img
film.render = render

if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = []; dv = 3
        for t in ts:
            HEADS.clear(); im = np.clip(render(t), 0, 255).astype(np.uint8); im = cv2.resize(im, (W // dv, H // dv), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{t:.2f}", (6, H // dv - 10), 0, .7, (0, 255, 255), 2); tiles.append(im)
        while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]), [1, 85]); sys.exit()
    out = sys.argv[2]; a = int(sys.argv[3]); b = int(sys.argv[4])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
