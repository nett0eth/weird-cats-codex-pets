import numpy as np
from PIL import Image
a = np.asarray(Image.open('a/kf40_1.png').convert('RGB')).copy()
o = a.copy()
H = 1024
# wall: tile the clean left strip x 0..92 over everything left of the window, y<730
strip = o[:730, 0:92]
for x0 in range(92, 660, 92):
    w = min(92, 660 - x0); a[:730, x0:x0 + w] = strip[:, :w]
a[:345, 660:] = np.concatenate([strip] * 5, 1)[:345, :364]
a[595:730, 660:870] = np.concatenate([strip] * 3, 1)[595:730, :210]
# baseboard
bb = o[728:776, 0:92]
for x0 in range(0, 870, 92):
    w = min(92, 870 - x0); a[728:776, x0:x0 + w] = bb[:, :w]
# floor: clean strip x 900..1024, rows 800..1024; rows 776..800 from x 0..92 region? use 900 strip shifted up
fl = o[800:1024, 900:1024].astype(np.float32)
lum = fl.mean(2).mean(1, keepdims=True)
for x0, sh in zip(range(0, 1024, 124), [0, 37, 71, 13, 52, 91, 25, 60, 9]):
    w = min(124, 1024 - x0); a[800:1024, x0:x0 + w] = np.roll(o[800:1024, 900:1024], sh, 1)[:, :w]
a[776:800, :870] = np.concatenate([o[776:800, 0:92]] * 10, 1)[:, :870]
# warm floor glow in the centre (lamp-like), cool edges
f = a.astype(np.float32); yy, xx = np.mgrid[0:H, 0:H]
g = np.clip(1 - np.hypot(xx - 512, (yy - 900) * 2.2) / 560, 0, 1); g = np.round(g * 6) / 6
fl_m = (yy >= 776)
f[fl_m] = f[fl_m] * (0.62 + 0.55 * g[fl_m])[:, None]
Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save('a/room42.png')
