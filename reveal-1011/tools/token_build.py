"""Final reveal token: static PNG (image) + 9-pose strip for the HTML viewer (animation_url).
usage: token_build.py <out-v2 dir> <sheets dir> <out dir> ids...
Frames come from cp_engine (v6, approved). Each frame is placed in a square box that maps 1:1 onto the
800x800 token frame, so frame 0 sits exactly where the token cat sits (bbox fitted, bottom aligned)."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import cp_engine as E

BG = {'Mid Blue': '#2D67AD', 'Dark Green': '#026340', 'Tan': '#D0B564', 'Mint': '#B3FBE5', 'Lime': '#B3FA03',
      'Navy': '#2F4872', 'Black': '#000101', 'Olive': '#566744', 'Brick': '#A85044', 'Bright Green': '#01BC1D'}
CANON_BG = {"1": "Mid Blue", "2": "Black", "3": "Tan", "4": "Black", "5": "Lime", "6": "Navy", "7": "Olive",
            "8": "Mint", "9": "Mid Blue", "10": "Mint", "11": "Bright Green", "13": "Navy", "15": "Lime",
            "17": "Mid Blue", "18": "Dark Green", "19": "Brick", "20": "Lime", "21": "Tan", "22": "Olive",
            "23": "Tan", "24": "Navy", "25": "Dark Green", "26": "Brick"}


def bbox(al):
    ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def background(meta, i):
    for a in meta['attributes']:
        if a['trait_type'] == 'Background':
            return a['value']
    return CANON_BG.get(str(i))


def run(src, sheets, od, i):
    meta = json.load(open(src / 'metadata' / f'{i}.json'))
    tok = src / 'images' / f'{i}.png'
    lg = {}
    frames = E.build(tok, [sheets / f'{i}.png'], E.D8, log=lg)
    ta = np.asarray(Image.open(tok).convert('RGBA'))[..., 3] > 0
    tx0, ty0, tx1, ty1 = bbox(ta)
    fx0, fy0, fx1, fy1 = bbox(frames[0][..., 3] > 0)
    s = (fy1 - fy0) / (ty1 - ty0)                 # native px per token px
    box = int(round(800 * s))
    cxT = (tx0 + tx1) / 2; cxF = (fx0 + fx1) / 2
    ox = int(round(cxF - cxT * s)); oy = int(round(fy1 - ty1 * s))   # box origin in frame coords
    H, W = frames[0].shape[:2]
    strip = Image.new('RGBA', (box * 9, box))
    for k, f in enumerate(frames):
        cv = np.zeros((box, box, 4), np.uint8)
        x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + box, W), min(oy + box, H)
        cv[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = f[y0:y1, x0:x1]
        strip.paste(Image.fromarray(cv, 'RGBA'), (k * box, 0))
    bgname = background(meta, i)
    od.mkdir(parents=True, exist_ok=True)
    strip.save(od / f'{i}-strip.png', optimize=True)
    im = Image.new('RGBA', (800, 800), BG.get(bgname, '#0c0d0f'))
    im.alpha_composite(Image.open(tok).convert('RGBA'))
    im.convert('RGB').save(od / f'{i}.png', optimize=True)
    hy0 = ty0; hrows = ta[ty0:ty0 + 185]; hxs = np.where(hrows.any(0))[0]
    hx = (hxs.min() + hxs.max()) / 2 / 800; hy = (ty0 + 95) / 800
    return {'id': i, 'hx': round(float(hx), 4), 'hy': round(float(hy), 4), 'bg': BG.get(bgname, '#0c0d0f'), 'bgname': bgname, 'box': box, 'scale': float(round(1 / s, 3)), 'seam': max(f['seam'] for f in lg['frames']), 'shift': max(abs(f['dx'])+abs(f['dy']) for f in lg['frames'])}


if __name__ == '__main__':
    src, sh, od = map(Path, sys.argv[1:4])
    from multiprocessing import Pool
    ids = list(range(int(sys.argv[4]), int(sys.argv[5]) + 1))
    def job(i):
        try: return run(src, sh, od, i)
        except Exception as e: return {'id': i, 'error': repr(e)}
    with Pool() as pl: out = pl.map(job, ids, chunksize=4)
    json.dump(out, open(od / 'build.json', 'w'), indent=1)
