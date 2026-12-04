# film2.py : "TWO DOORS LEFT" (04/12/2026). 120 BPM, bar = 2 s, music drop at 2.0 s.
# H3 takes (corridor, knob, server, space) + room plates, Codex Pets drawn by code from the original atlases.
import os, sys, math, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pet
from film import text_layer, paste_rgba, logo_w, depurple, slam, YEL, BG, S
FPS = 30; DUR = 34.5
GRN = (110, 230, 40); BLU = (255, 150, 40)
OH = S + 'oh/'

_vid = {}
def vframe(name, st):
    if name not in _vid:
        cap = cv2.VideoCapture(OH + name); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _vid[name] = fr
    fr = _vid[name]; return fr[int(np.clip(st * 24, 0, len(fr) - 1))]

_pl = {}
def plate_img(name):
    if name not in _pl: _pl[name] = depurple(cv2.imread(OH + name).astype(np.float32))
    return _pl[name]

def cover_geo(f, W, H, fx, fy, z):
    h, w = f.shape[:2]; s = max(W / w, H / h) * z; nw, nh = math.ceil(w * s), math.ceil(h * s)
    x0 = int(np.clip(fx * nw - W / 2, 0, nw - W)); y0 = int(np.clip(fy * nh - H / 2, 0, nh - H))
    M = np.float32([[s, 0, -x0], [0, s, -y0]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR), (s, x0, y0)

# shots: (t0, t1, kind, src, st0, speed, z0, z1, fx0, fx1, fy, pets[(n, px, py)])
SHOTS = [
 (0.0, 2.0, 'cold'),
 (2.0, 4.0, 'vid', 'openhouse_s02_t1.mp4', 0.6, 1.6, 1.05, 1.25, .5, .5, .5, []),
 (4.0, 5.0, 'vid', 'openhouse_s01_t1.mp4', 0.1, 1.5, 1.0, 1.06, .5, .5, .5, []),
 (5.0, 6.0, 'vid', 'openhouse_s04_t1.mp4', 3.2, 1.0, 1.0, 1.06, .62, .62, .5, []),
 (6.0, 7.0, 'png', 'clean_space.png', 0, 1, 1.12, 1.2, .5, .5, .55, [(24, .52, .88)]),
 (7.0, 8.0, 'png', 'clean_jungle.png', 0, 1, 1.12, 1.2, .55, .55, .55, [(2, .6, .86)]),
 (8.0, 9.0, 'png', 'clean_cabin.png', 0, 1, 1.12, 1.2, .5, .5, .55, [(1, .52, .84)]),
 (9.0, 10.0, 'png', 'clean_gamer.png', 0, 1, 1.12, 1.2, .55, .55, .55, [(7, .62, .87)]),
 (10.0, 11.0, 'png', 'clean_neon.png', 0, 1, 1.12, 1.2, .5, .5, .55, [(10, .5, .87)]),
 (11.0, 12.0, 'png', 'clean_gold.png', 0, 1, 1.12, 1.2, .45, .45, .55, [(20, .44, .9)]),
 (12.0, 13.0, 'png', 'clean_library.png', 0, 1, 1.12, 1.2, .55, .55, .55, [(24, .6, .88)]),
 (13.0, 15.0, 'room', 'emptyroom.png', 0, 1, 1.05, 1.15, .5, .5, .55, [(10, .5, .84)]),
 (15.0, 15.5, 'png', 'clean_trader.png', 0, 1, 1.25, 1.3, .55, .55, .6, [(2, .55, .87)]),
 (15.5, 16.0, 'png', 'clean_sakura.png', 0, 1, 1.25, 1.3, .5, .5, .6, [(7, .5, .87)]),
 (16.0, 16.5, 'png', 'clean_underwater.png', 0, 1, 1.25, 1.3, .35, .35, .6, [(1, .32, .88)]),
 (16.5, 17.0, 'png', 'clean_server.png', 0, 1, 1.25, 1.3, .5, .5, .6, [(20, .45, .88)]),
 (17.0, 20.0, 'vid', 'openhouse_s02_t2.mp4', 0.5, 1.0, 1.0, 1.35, .5, .5, .5, []),
 (20.0, 22.0, 'png', 'darkdoor.png', 0, 1, 1.0, 1.06, .5, .5, .5, []),
 (22.0, 24.0, 'door', 'darkdoor.png', 0, 1, 2.0, 2.15, .12, .12, .55, [(10, .09, .9), (7, .17, .9)]),
 (24.0, 26.0, 'door', 'darkdoor.png', 0, 1, 2.0, 2.15, .72, .72, .55, [(1, .66, .9), (24, .75, .9)]),
 (26.0, 28.0, 'vid', 'openhouse_s01_t2.mp4', 0.4, 2.2, 1.0, 1.12, .5, .5, .5, []),
 (28.0, DUR, 'end'),
]
TEXTS = [  # (t0, t1, txt, y_h, y_v, size_h, size_v, colour)
 (0.4, 1.95, 'IT WATCHES BACK.', .86, .8, 110, 84, None),
 (2.0, 3.95, 'THE CROSSING.', .14, .2, 130, 100, None),
 (5.0, 6.95, 'SAME CATS.', .14, .2, 130, 100, None),
 (7.0, 8.95, 'DIFFERENT REALITY.', .14, .2, 120, 82, None),
 (9.0, 10.95, '30M+ VIEWS ON GIPHY.', .14, .2, 110, 70, None),
 (11.0, 12.95, 'HOLD A CAT.', .14, .2, 130, 100, None),
 (13.0, 14.95, 'GET A ROOM.', .14, .2, 130, 100, YEL),
 (15.0, 15.45, 'ARCADE.', .5, .3, 150, 120, None),
 (15.5, 15.95, 'PFP TOOLS.', .5, .3, 150, 110, None),
 (16.0, 16.45, 'GIF MAKER.', .5, .3, 150, 110, None),
 (16.5, 16.95, 'PET ITEMS.', .5, .3, 150, 110, None),
 (17.0, 19.9, 'TWO DAYS. FOUR DOORS.', .14, .2, 110, 76, None),
 (18.4, 19.9, 'TWO ALREADY OPEN.', .86, .8, 90, 70, (200, 200, 200)),
 (20.9, 21.95, 'TWO DOORS LEFT.', .5, .45, 150, 104, None),
 (22.0, 23.95, 'FCFS', .16, .2, 170, 140, GRN),
 (22.25, 23.95, '13:00-16:00 UTC', .3, .29, 90, 72, None),
 (24.0, 25.95, 'PUBLIC', .16, .2, 170, 140, BLU),
 (24.25, 25.95, 'FROM 16:00 UTC', .3, .29, 90, 72, None),
 (26.0, 27.6, 'YOUR TICKET PICKS THE DOOR.', .86, .82, 90, 60, None),
]
KNOCKS = [20.2, 20.45, 20.7]
HITS = [2.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 15.5, 16.0, 16.5, 17.0, 22.0, 24.0, 26.0, 28.0]

_lk = {}
def look(n, t, ph):
    if n not in _lk: _lk[n] = pet.look_script(n * 11 + 5, 40, rate=1.1)
    rc = pet.look_cell(_lk[n], t + ph)
    return pet.IDLE[int((t + ph) / .16) % len(pet.IDLE)] if rc == pet.FRONT else rc

def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]

def place(geo, px, py, f, V, W, H):
    s, x0, y0 = geo; h, w = f.shape[:2]
    return px * w * s - x0, py * h * s - y0, s

def plate_shot(s, t, W, H, V):
    t0, t1, kind, src, st0, sp, z0, z1, fx0, fx1, fy, pets = s
    u = (t - t0) / (t1 - t0)
    z = z0 + (z1 - z0) * u; fx = fx0 + (fx1 - fx0) * u
    z *= 1 + .05 * max(0, 1 - (t - t0) / .2) ** 2
    if kind == 'vid': f = depurple(vframe(src, st0 + (t - t0) * sp).astype(np.float32))
    else: f = plate_img(src)
    if kind == 'room' and t < 14.0: f = plate_img('emptyroom-dark.png')          # lights on at the beat
    if V: z *= 1.0
    img, geo = cover_geo(f, W, H, fx, fy, z)
    for j, (n, px, py) in enumerate(pets):
        X, Y, sc = place(geo, px, py, f, V, W, H)
        k = sc * 1.75 * (.8 if V else 1.0)
        if V: X = W * .5
        if kind == 'door': X = W * ((.36 + .28 * j) if not V else (.3 + .4 * j)); Y = H * (.95 if not V else .9); k = 2.1 if not V else 2.3
        rc = look(n, t, j * .37); hop = 0.0
        if kind == 'room':
            v = t - 14.0
            if v < 0: continue
            if v < .7: rc = pet.HOP[int(v / .12) % 5]; hop = abs(math.sin(v / .7 * math.pi)) * 60 * k
        v = t - t0 - .15 - j * .12
        if kind == 'door' and 0 <= v < .6: rc = pet.HOP[int(v / .12) % 5]; hop = abs(math.sin(v / .6 * math.pi)) * 30 * k
        tint = pet.scene_tint(img, X, Y, k, .12)
        pet.draw(img, n, rc, X, Y, k, hop=hop, tint=tint, glow=0.0, shadow=.75)
    if kind == 'door':
        col = GRN if t < 24 else BLU                                              # the phase colour leaks from the door
        g = np.zeros_like(img); g[:] = col; img = img * .78 + g * .12
    return img

def cold(img, t, W, H, V):
    img[:] = BG
    n = 10; sc = (5.2 if not V else 4.4)
    x = W * (.25 + .5 * (.5 - .5 * math.cos(min(1, t / 1.5) * math.pi))); y = H * .2
    # the head follows the cursor: pick the look cell by the cursor's side, front when centred
    dx = (x - W / 2) / (W / 2)
    i = int(np.clip(round(5 + dx * 4), 1, 9)) if t < 1.5 else 5
    rc = pet.SEQ[i] if i != 5 else pet.IDLE[int(t / .16) % len(pet.IDLE)]
    pet.draw(img, n, rc, W / 2, H * (.98 if not V else .7), sc, glow=0.0, shadow=0)
    if t < 1.5:
        pts = np.array([[0, 0], [0, 17], [4, 13], [7, 20], [10, 19], [7, 12], [12, 12]], np.float32) * 3.6
        p = (pts + [x, y]).astype(np.int32); cv2.fillPoly(img, [p], (255, 255, 255)); cv2.polylines(img, [p], True, (0, 0, 0), 3)

END_PETS = [10, 7, 2, 1, 20, 24]
def end_card(img, t, W, H, V):
    u = t - 28.0
    img[:] = BG; img += (255 - img) * max(0, 1 - u / .35) ** 2
    L = logo_w(W * (.5 if not V else .8)); paste_rgba(img, L, W / 2, H * (.24 if not V else .28), 1 + .4 * max(0, 1 - u / .12) ** 2)
    if u > .5: paste_rgba(img, text_layer('FCFS TODAY. 13:00 UTC.', 84 if not V else 72, YEL), W / 2, H * (.44 if not V else .42), 1 + .45 * max(0, 1 - (u - .5) / .12) ** 2)
    if u > 1.0: paste_rgba(img, text_layer('PUBLIC 16:00 UTC.', 64 if not V else 58), W / 2, H * (.54 if not V else .48), 1 + .35 * max(0, 1 - (u - 1.0) / .12) ** 2)
    if u > 1.5: paste_rgba(img, text_layer('ONLY ON OPENSEA.', 56 if not V else 52, (200, 200, 200)), W / 2, H * (.63 if not V else .54), 1.0, min(1, (u - 1.5) / .2))
    sc = 1.15; gap = W * (.13 if not V else .16); y = H * (.93 if not V else .72)
    for j, n in enumerate(END_PETS):
        X = W / 2 + (j - 2.5) * gap; rc = look(n, t, j * .37); hop = 0.0; v = u - .2 - j * .07
        if 0 <= v < .6: rc = pet.HOP[int(v / .12) % 5]; hop = abs(math.sin(v / .6 * math.pi)) * 30 * sc
        pet.draw(img, n, rc, X, y, sc, hop=hop, glow=0.0, shadow=.7)
    if t > 33.0: img *= max(0, (DUR - t) / (DUR - 33.0)) ** 1.3

def render(t, V):
    W, H = (1080, 1920) if V else (1920, 1080)
    s = shot_at(t); img = np.zeros((H, W, 3), np.float32)
    if s[2] == 'cold': cold(img, t, W, H, V)
    elif s[2] == 'end': end_card(img, t, W, H, V)
    else: img = plate_shot(s, t, W, H, V)
    if s[2] == 'png' and s[3] == 'darkdoor.png':                                    # music stops: dark hall, three knocks
        img *= .35 + .3 * any(0 <= t - k < .12 for k in KNOCKS)
        for k in KNOCKS:
            if 0 <= t - k < .1: img = np.roll(img, int(12 * (1 if int((t - k) * 60) % 2 else -1)), axis=1)
    for h0 in HITS:
        if 0 <= t - h0 < .1 and s[2] not in ('cold', 'end'): img = img * (1 + .25 * (1 - (t - h0) / .1))
    if s[3:4] == ('openhouse_s01_t2.mp4',) and t > 27.0: img += (255 - img) * min(1, ((t - 27.0) / 1.0) ** 2)
    if t < .3: img *= t / .3
    for (a, b, txt, yh, yv, sh_, sv, col) in TEXTS:
        slam(img, t, a, b, txt, yv if V else yh, sv if V else sh_, col or (255, 255, 255))
    if 2.0 <= t < 2.12: img += (255 - img) * .6 * (1 - (t - 2.0) / .12)
    if s[2] not in ('cold', 'end'):
        L = logo_w(W * (.13 if not V else .24)); m = int(W * .022)
        paste_rgba(img, L, m + L.shape[1] / 2, m + L.shape[0] / 2, 1.0, .9)
    return img

if __name__ == '__main__':
    V = sys.argv[1] == 'v'; W, H = (1080, 1920) if V else (1920, 1080)
    if sys.argv[2] == 'preview':
        ts = [float(x) for x in sys.argv[3].split(',')]; tiles = []; dv = 3
        for t in ts:
            im = np.clip(render(t, V), 0, 255).astype(np.uint8); im = cv2.resize(im, (W // dv, H // dv), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{t:.2f}", (6, H // dv - 10), 0, .7, (0, 255, 255), 2); tiles.append(im)
        cols = 4 if not V else 6
        while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(sys.argv[4], np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [1, 85]); sys.exit()
    out = sys.argv[3]; a = int(sys.argv[4]) if len(sys.argv) > 4 else 0; b = int(sys.argv[5]) if len(sys.argv) > 5 else int(DUR * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(np.clip(render(i / FPS, V), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('done', out, a, b)
