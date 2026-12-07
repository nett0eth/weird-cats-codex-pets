# film3.py : WHO OWNS WHO? v3 (clearer: the District, the Weirdos, one twist). Reuses film.py shots, re-timed.
import sys, json, os
import numpy as np, cv2
import film
from film import *
G3 = json.load(open(S + 'edit/geo3.json')) if os.path.exists(S + 'edit/geo3.json') else {}
T.clear(); T.update(aerial=0.0, street=2.4, quick=4.8, doorway=7.2, weirdos=9.6, shoulder=16.8, close=19.2, build=21.6, desk=24.0, who=26.4, reveal=30.0, end=34.8)

def rain(img, t, n=140, seed=4, a=.22):
    h, w = img.shape[:2]; r = np.random.default_rng(seed)
    x = r.uniform(0, w, n); y0 = r.uniform(0, h, n); sp = r.uniform(1.6, 2.6, n) * h; ln = r.integers(18, 46, n)
    for i in range(n):
        yy = int((y0[i] + sp[i] * t) % h); xx = int((x[i] - .12 * (yy)) % w); q = int(ln[i])
        img[yy:yy + q, xx:xx + 2] = img[yy:yy + q, xx:xx + 2] * (1 - a) + 215 * a
    return img

def sh_aerial(t):
    u = t / 2.4; return lift(plate(G3.get('aerial_take', 'aerial'), G3.get('aerial_off', .3) + t * 1.2, 1.0, 1.08, u), 1.15, .9, 0)
def sh_street(t):
    a = T['street']; u = (t - a) / 2.4; return lift(plate(G3.get('street_take', 'street'), G3.get('street_off', .8) + (t - a) * 1.5, 1.0, 1.08, u), 1.15, .9, 0)

# the Weirdos: (plate, pet, feet x,y native px, scale, clip offset, zoom focus x)
WEIRDOS = G3.get('weirdos', [['humanbox', 10, [1400, 1020], 2.3, .6, .6], ['weirdo2', 2, [1300, 950], 2.0, .6, .5], ['weirdo3', 6, [1300, 950], 2.0, .6, .5]])
def sh_weirdos(t):
    a = T['weirdos']; d = 7.2 / len(WEIRDOS); i = min(len(WEIRDOS) - 1, int((t - a) / d)); b = a + i * d; u = (t - b) / d
    name, n, feet, sc, off, fx = WEIRDOS[i]
    fr = lift(plate(name, off + (t - b) * 1.25, raw=True), 1.2, .88, 0)
    px, py = feet
    # the cat turns its head first (toward the human, then to us); the human's own head turn in the take follows
    key = 'w%d' % i
    hx, hy = G3.get('w_look', [[700, 380]] * 9)[i]
    if key not in HEADS: HEADS[key] = Head(n, lambda tt: ((hx, hy) if tt < b + d * .55 else None), b - 1.0, lag=0, step=1 / 9, start=8)
    rc = HEADS[key].cell(t, px, py - 120 * sc)
    if rc == pet.FRONT: rc = idle(t, i * .3)
    pet.draw(fr, n, rc, px, py, sc, tint=pet.scene_tint(fr, px, py, sc, .22), glow=0.0, shadow=.7)
    z0 = 1.13 if i == 0 else 1.0
    return cover(fr, W, H, fx, .8, z0 + .08 * ease(u))[0]

film.ORDER[:] = ['aerial', 'street', 'quick', 'doorway', 'weirdos', 'shoulder', 'close', 'build', 'desk', 'who', 'reveal', 'end']
film.FN.update(aerial=sh_aerial, street=sh_street, weirdos=sh_weirdos)
film.TEXTS[:] = [
    (0.5, 2.3, 'IN THE DISTRICT', .84, 140, WHITE),
    (2.6, 4.7, 'EVERY CAT HAS A ROOM', .84, 140, YEL),
    (7.4, 8.3, 'AND EVERY ROOM', .16, 120, WHITE),
    (8.3, 9.5, 'HAS A WEIRDO', .16, 150, YEL),
    (9.6, 11.9, 'MEET THE WEIRDOS', .085, 130, YEL),
    (17.0, 19.1, 'THEY THINK THEY OWN THE CATS', .92, 104, WHITE),
    (19.6, 21.5, 'THE CATS DISAGREE', .14, 150, YEL),
    (22.8, 23.95, 'THE CATS PICKED THEM', .50, 170, YEL),
    (24.5, 26.3, 'NOW LOOK AGAIN', .90, 110, WHITE),
    (26.4, 29.95, 'WHO OWNS WHO?', .935, 130, YEL),
    (30.4, 32.3, 'THE REVEAL IS WAITING', .20, 130, WHITE),
    (32.4, 34.7, 'THE CATS ARE STILL CHOOSING', .20, 116, YEL),
]
film.HITS[:] = [2.4, 4.8, 7.2, 9.6, 12.0, 14.4, 16.8, 19.2, 21.6, 22.8, 26.4, 30.0, 34.8]
_r0 = film.render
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
        while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]), [1, 85]); sys.exit()
    if sys.argv[1] == 'cover':
        cv2.imwrite(sys.argv[2], np.clip(render(28.3), 0, 255).astype(np.uint8)); sys.exit()
    out = sys.argv[2]; a = int(sys.argv[3]); b = int(sys.argv[4])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
