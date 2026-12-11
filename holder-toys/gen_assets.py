"""Build every per-token holder file for the District and Plush pages.

    python gen_assets.py STRIPS_DIR PLUSH_DIR OUT_DIR [ids...]

For each token id (default 1..1011):
  pet/<id>.webp        Codex Pet v2 atlas in pixel art (from the reveal head-turn strip)
  pet/<id>.zip         pet.json + spritesheet.webp, install into ~/.codex/pets/weird-cats-nft-<id>/
  strip/<id>.webp      17-frame pixel strip (16 look dirs + front) 1632x104, for the Plush page roster
If PLUSH_DIR/<id>.png exists (felt head from GPT):
  plush/<id>.png       felt plush, transparent, square
  rig/<id>/meta.json   + base.webp: base-only rig for the Plush page machine (engine.js)
  plushpet/<id>.zip    Codex Pet v2 of the felt head (float, tilt, ?, dots, bulb)
"""
import io, json, math, sys, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from build_pet import build as build_pixel_atlas, CW, CH

def zip_pet(atlas, pid, name, desc):
    buf = io.BytesIO()
    a = atlas.getchannel('A').point(lambda v: 0 if v < 3 else v); atlas.putalpha(a)
    atlas.save(buf, 'WEBP', lossless=True, exact=True, method=6)
    man = {"id": pid, "displayName": name, "description": desc,
           "spritesheetPath": "spritesheet.webp", "spriteVersionNumber": 2, "kind": "animal"}
    z = io.BytesIO()
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        f.writestr('pet.json', json.dumps(man, indent=2) + '\n')
        f.writestr('spritesheet.webp', buf.getvalue())
    return buf.getvalue(), z.getvalue()

def pixel_strip(atlas):
    out = Image.new('RGBA', (96 * 17, 104), (0, 0, 0, 0))
    for d in range(16):
        r, c = 9 + d // 8, d % 8
        cell = atlas.crop((c * CW, r * CH, (c + 1) * CW, (r + 1) * CH)).resize((96, 104), Image.NEAREST)
        out.alpha_composite(cell, (d * 96, 0))
    cell = atlas.crop((6 * CW, 0, 7 * CW, CH)).resize((96, 104), Image.NEAREST)
    out.alpha_composite(cell, (16 * 96, 0))
    return out

# ---------------- felt plush ----------------
def square(im):
    im = im.convert('RGBA'); bb = im.getbbox(); im = im.crop(bb)
    s = int(max(im.size) * 1.12)
    c = Image.new('RGBA', (s, s)); c.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2))
    return c

def fx_text(ch, size, color):
    """Tiny glyph bubbles drawn with shapes (no fonts needed)."""
    im = Image.new('RGBA', (size, size)); d = ImageDraw.Draw(im); w = size
    if ch == '?':
        d.arc((w * .22, w * .05, w * .78, w * .55), 200, 20, fill=color, width=max(3, w // 8))
        d.line((w * .62, w * .45, w * .5, w * .62), fill=color, width=max(3, w // 8))
        d.ellipse((w * .42, w * .76, w * .58, w * .92), fill=color)
    elif ch == '!':
        d.rounded_rectangle((w * .42, w * .05, w * .58, w * .62), radius=w // 10, fill=color)
        d.ellipse((w * .41, w * .74, w * .59, w * .92), fill=color)
    return im

def dots(n_on, size=46):
    im = Image.new('RGBA', (size, 14)); d = ImageDraw.Draw(im)
    for i in range(3):
        col = (255, 255, 255, 255) if i < n_on else (150, 160, 170, 200)
        d.ellipse((2 + i * 15, 2, 12 + i * 15, 12), fill=col)
    return im

def bulb(glow):
    im = Image.new('RGBA', (40, 40)); d = ImageDraw.Draw(im)
    if glow:
        g = Image.new('RGBA', (40, 40)); ImageDraw.Draw(g).ellipse((2, 0, 38, 36), fill=(255, 210, 80, int(110 * glow)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
    d.ellipse((11, 6, 29, 24), fill=(255, 214, 90, 255)); d.rectangle((15, 24, 25, 31), fill=(190, 190, 200, 255))
    return im

def plush_frame(head, dx=0, dy=0, rot=0, sx=1.0, sy=1.0, extra=None):
    """head: square RGBA. Draw it inside one 192x208 cell (at 2x, then downsampled)."""
    S = 2; W, H = CW * S, CH * S
    base = int(178 * S)
    h = head.resize((max(1, int(base * sx)), max(1, int(base * sy))), Image.LANCZOS)
    if rot: h = h.rotate(rot, resample=Image.BICUBIC, expand=True)
    cell = Image.new('RGBA', (W, H))
    # soft floor shadow
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).ellipse((W * .3, H * .91, W * .7, H * .97), fill=(0, 0, 0, 70))
    cell.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    x = (W - h.width) // 2 + int(dx * S); y = int(H * .9) - h.height + int(dy * S)
    cell.alpha_composite(h, (x, max(0, y)))
    if extra:
        for e, (ex, ey) in extra:
            e2 = e.resize((e.width * S, e.height * S), Image.LANCZOS)
            cell.alpha_composite(e2, (int(ex * S), int(ey * S)))
    return cell.resize((CW, CH), Image.LANCZOS)

def plush_atlas(head):
    A = Image.new('RGBA', (CW * 8, CH * 11))
    put = lambda r, c, im: A.alpha_composite(im, (c * CW, r * CH))
    bob = lambda k, n: -4 * (1 - math.cos(2 * math.pi * k / n)) / 2
    for c in range(6): put(0, c, plush_frame(head, dy=bob(c, 6)))
    put(0, 6, plush_frame(head))                                  # rest pose (site pages use col 6)
    for c in range(8):
        hop = -6 * abs(math.sin(math.pi * c / 4))
        put(1, c, plush_frame(head, dx=3, dy=hop, rot=-6 + 3 * math.sin(math.pi * c / 2)))
        put(2, c, plush_frame(head, dx=-3, dy=hop, rot=6 - 3 * math.sin(math.pi * c / 2)))
    for c, r in enumerate([0, 8, 0, -8]): put(3, c, plush_frame(head, rot=r, dy=-2))
    for c, (dy, sx, sy) in enumerate([(2, 1.06, .92), (-14, .96, 1.05), (-24, 1, 1), (-12, .97, 1.03), (2, 1.06, .93)]):
        put(4, c, plush_frame(head, dy=dy, sx=sx, sy=sy))
    for c in range(8):                                            # failed: squish + shake + "!"
        put(5, c, plush_frame(head, dx=(-2, 2)[c % 2], dy=3, sx=1.05, sy=.93,
                              extra=[(fx_text('!', 30, (255, 92, 92, 255)), (150, 8))]))
    for c in range(6): put(6, c, plush_frame(head, rot=(-4, 4)[c // 3 % 2], dy=bob(c, 6), extra=[(fx_text('?', 30, (255, 230, 120, 255)), (150, 8))]))
    for c in range(6): put(7, c, plush_frame(head, dy=bob(c, 6), extra=[(dots(c % 4), (73, 6))]))
    for c in range(6): put(8, c, plush_frame(head, dy=bob(c, 6), extra=[(bulb(.4 + .6 * (c % 2)), (146, 4))]))
    for d in range(16):
        a = 2 * math.pi * d / 16
        dx, dy = 7 * math.sin(a), -5 * math.cos(a)
        put(9 + d // 8, d % 8, plush_frame(head, dx=dx, dy=dy, rot=-4 * math.sin(a), sx=1 - .04 * abs(math.sin(a))))
    return A

def rig_base(head):
    """Frame the felt head like the original Plush Pets rigs (627 canvas, collar on y=611, centred, ~590 tall)
    so the machine shows it at the same size and height as Lucky and friends."""
    im = head.convert('RGBA'); im = im.crop(im.getbbox())
    k = min(560 / im.width, 600 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', (627, 627), (0, 0, 0, 0))
    c.alpha_composite(im, (round(313.5 - im.width / 2), 611 - im.height))
    return c

def main():
    strips, plushes, out = map(Path, sys.argv[1:4])
    ids = [int(a) for a in sys.argv[4:]] or list(range(1, 1012))
    for d in ('pet', 'strip', 'plush', 'rig', 'plushpet'): (out / d).mkdir(parents=True, exist_ok=True)
    for i in ids:
        atlas = build_pixel_atlas(strips / f'{i}.png')
        pid = f'weird-cats-nft-{i}'
        webp, z = zip_pet(atlas, pid, f'Weird Cat #{i}', f'Weird Cat #{i} as a Codex Pet. Looks back at your cursor.')
        (out / 'pet' / f'{i}.webp').write_bytes(webp); (out / 'pet' / f'{i}.zip').write_bytes(z)
        pixel_strip(atlas).save(out / 'strip' / f'{i}.webp', lossless=True, method=6)
        p = plushes / f'{i}.png'
        if p.exists():
            head = square(Image.open(p))
            head.resize((1024, 1024), Image.LANCZOS).save(out / 'plush' / f'{i}.png', optimize=True)
            rd = out / 'rig' / str(i); rd.mkdir(exist_ok=True)
            rig_base(head).save(rd / 'base.webp', quality=94, method=6)
            (rd / 'meta.json').write_text(json.dumps({"name": f"#{i}", "layers": [
                {"id": "base", "role": "base", "file": "base.webp", "origin": [50, 62]}],
                "anchors": {"top": -23, "right": 23}}))
            _, z = zip_pet(plush_atlas(head), f'weird-cats-plush-nft-{i}', f'Weird Cat #{i} - Plush',
                           f'Felt plush of Weird Cat #{i}: floats, thinks in three dots and lights a bulb when the work is ready.')
            (out / 'plushpet' / f'{i}.zip').write_bytes(z)
        print(i, flush=True)

if __name__ == '__main__':
    main()
