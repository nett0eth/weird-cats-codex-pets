"""Final reveal package for tokens 1..N: <out>/images/i.png, <out>/strips/i.png, <out>/html/i.html, <out>/metadata/i (no ext).
Usage: meta_build.py <out-v2> <final> <out> N
image / animation_url use placeholder IMAGES_CID (one directory: images/ strips/ html/), swapped after IPFS upload."""
import sys, json, re, shutil, collections
from pathlib import Path

src, fin, out, N = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
viewer = (Path(__file__).parent / 'viewer.js').read_text()
build = {o['id']: o for o in json.load(open(fin / 'build.json')) if 'error' not in o}
for d in ('images', 'html', 'metadata'):
    (out / d).mkdir(parents=True, exist_ok=True)
CODE = re.compile(r'^[EV]\d{2} ')
DESC = "Weird Cats. Pixel cats that look back: move your cursor (or finger) and the cat turns its head to follow you."

HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Weird Cat #{i}</title><style>html,body{{margin:0;height:100%;background:{bg};overflow:hidden}}
.wc{{position:absolute;left:50%;top:50%;width:min(100vw,100vh);height:min(100vw,100vh);transform:translate(-50%,-50%);
background-repeat:no-repeat;background-size:900% 100%;image-rendering:auto}}</style></head>
<body><div class="wc" data-strip="../strips/{i}.png" data-hx="{hx}" data-hy="{hy}"></div>
<script>{js}</script></body></html>"""

seen = collections.defaultdict(set)
for i in range(1, N + 1):
    m = json.load(open(src / 'metadata' / f'{i}.json'))
    o = build[i]
    attrs = []
    for a in m['attributes']:
        v = CODE.sub('', a['value'])
        seen[a['trait_type']].add((a['value'], v))
        attrs.append({'trait_type': a['trait_type'], 'value': v})
    if i <= 28:
        attrs.append({'trait_type': 'Background', 'value': o['bgname'] or 'Charcoal'})
    meta = {'name': f'Weird Cat #{i}', 'description': DESC,
            'image': f'ipfs://IMAGES_CID/images/{i}.png',
            'animation_url': f'ipfs://IMAGES_CID/html/{i}.html',
            'attributes': attrs}
    (out / 'metadata' / str(i)).write_text(json.dumps(meta, indent=1))
    shutil.copy(fin / f'{i}.png', out / 'images' / f'{i}.png')
    (out / 'strips').mkdir(exist_ok=True)
    shutil.copy(fin / f'{i}-strip.png', out / 'strips' / f'{i}.png')
    (out / 'html' / f'{i}.html').write_text(HTML.format(i=i, bg=o['bg'], hx=o['hx'], hy=o['hy'], js=viewer))
# collisions after stripping codes
for k, pairs in seen.items():
    cl = collections.defaultdict(set)
    for raw, v in pairs: cl[v].add(raw)
    bad = {v: r for v, r in cl.items() if len(r) > 1}
    if bad: print('COLLISION', k, bad)
print('ok', N)
