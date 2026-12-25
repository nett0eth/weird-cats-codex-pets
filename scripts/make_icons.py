"""Makes the app and tray icons from the first cat's idle frame (facing you).
python3 scripts/make_icons.py   (needs Pillow)"""
import json, os
from PIL import Image, ImageDraw
root = os.path.join(os.path.dirname(__file__), '..')
pack = json.load(open(os.path.join(root, 'src/art/pack.json')))
W, H = pack['frameW'], pack['frameH']
row = pack['clips']['idle']['row']
sheet = Image.open(os.path.join(root, 'src/art', pack['cats'][0]['sheet'])).convert('RGBA')
cat = sheet.crop((0, row * H, W, row * H + H))
cat = cat.crop(cat.getbbox())

def icon(size, pad, bg=None, mono=False):
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    if bg:
        ImageDraw.Draw(out).rounded_rectangle([size * .04, size * .04, size * .96, size * .96], radius=size * .2, fill=bg)
    k = size * (1 - 2 * pad) / max(cat.size)
    c = cat.resize((max(1, round(cat.width * k)), max(1, round(cat.height * k))), Image.LANCZOS)
    if mono:
        a = c.split()[3]; c = Image.new('RGBA', c.size, (0, 0, 0, 255)); c.putalpha(a)
    out.alpha_composite(c, ((size - c.width) // 2, (size - c.height) // 2))
    return out

icon(1024, .12, '#e9e6df').save(os.path.join(root, 'build/icon.png'))
icon(32, 0).save(os.path.join(root, 'src/icons/tray.png'))
icon(16, 0, mono=True).save(os.path.join(root, 'src/icons/trayTemplate.png'))
icon(32, 0, mono=True).save(os.path.join(root, 'src/icons/trayTemplate@2x.png'))
print('icons written')
