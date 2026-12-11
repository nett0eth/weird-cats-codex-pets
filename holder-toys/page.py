import base64, json, os, sys
IDS = [45, 94, 152, 303, 333, 89]
PLUSH = {i: f'plush_gpt/{i}.png' for i in IDS if os.path.exists(f'plush_gpt/{i}.png')}
def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
atlas = {i: b64(f'out/weird-cats-nft-{i}.webp', 'image/webp') for i in IDS}
token = {i: b64(f'img_small/{i}.png', 'image/png') for i in IDS}
plush = {i: b64(p, 'image/png') for i, p in PLUSH.items()}
from PIL import Image
BG = {str(i): '#%02x%02x%02x' % Image.open(f'img/{i}.png').convert('RGB').getpixel((3,3)) for i in IDS}
data = json.dumps({'ids': IDS, 'atlas': {str(k): v for k, v in atlas.items()}, 'token': {str(k): v for k, v in token.items()},
                   'plush': {str(k): v for k, v in plush.items()}, 'bg': BG})
html = open('page.html').read().replace('/*DATA*/null', data)
open('preview.html', 'w').write(html)
print(len(html) // 1024, 'KB', 'plush', list(PLUSH))
