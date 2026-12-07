import numpy as np
from PIL import Image
import caption_v2_ext as CAP
CAP.G['+'] = ['......', '..##..', '..##..', '######', '######', '..##..', '..##..']
def grid_mask(text, unit):
    g = CAP.glyph_grid(text); return np.repeat(np.repeat(g, unit, 0), unit, 1)
def radial(w, h, col, amax):
    yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip(1 - d, 0, 1) ** 1.6 * amax; im = np.zeros((h, w, 4), np.uint8); im[..., :3] = col; im[..., 3] = a.astype(np.uint8)
    return Image.fromarray(im)
