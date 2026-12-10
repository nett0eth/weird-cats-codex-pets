# REVEAL HOME (12/10): swaps the Crossing hero on the live home for the "They look back" wall.
# Run on a FRESH copy of the live home downloaded to ./live/index.html.
#   py aplicar.py            -> Makers block hidden (default, until Netto says "liga os makers")
#   py aplicar.py --makers   -> Makers block visible
# Output: ./stage/public_html/index.html + reveal-home.css/js + assets/reveal-home/wall.webp
# Every structural replacement must match exactly once (assert), so a changed live file stops the script.
import pathlib, re, shutil, sys
H = pathlib.Path(__file__).parent
LIVE, OUT = H / 'live', H / 'stage' / 'public_html'
VER = 'rv1210c'
OS = 'https://opensea.io/collection/weirdcats-nft/overview'
MAKERS = '--makers' in sys.argv

s = (LIVE / 'index.html').read_text(encoding='utf-8')
nl = '\r\n' if '\r\n' in s else '\n'
sec = (H / 'reveal-section.html').read_text(encoding='utf-8').replace('\r\n', '\n')
if MAKERS: sec = sec.replace('data-makers="off"', 'data-makers="on"')
sec = sec.replace('\n', nl)

# 1. hero: the Crossing section out, the wall in (the corridor of doors below stays)
assert s.count('    <!-- THE CROSSING') == 1, 'crossing start marker'
assert s.count('    <!-- Second section: a corridor of doors') == 1, 'corridor marker'
a = s.index('    <!-- THE CROSSING'); b = s.index('    <!-- Second section: a corridor of doors')
assert a < b, 'marker order'
s = s[:a] + sec + nl + nl + s[b:]
assert 'id="cx"' not in s, 'crossing leftovers'

# 2. css / js / preload
s, k = re.subn(r'<link rel="stylesheet" href="\./crossing-home\.css\?v=[\w]+">', f'<link rel="stylesheet" href="./reveal-home.css?v={VER}">', s); assert k == 1, f'home css ({k})'
s, k = re.subn(r'<script src="\./crossing-home\.js\?v=[\w]+" defer></script>', f'<script src="./reveal-home.js?v={VER}" defer></script>', s); assert k == 1, f'home js ({k})'
s, k = re.subn(r'<link rel="preload" as="image" href="\./assets/crossing/portal\.webp"[^>]*>', '<link rel="preload" as="image" href="./assets/reveal-home/wall.webp" fetchpriority="high">', s)
print('preload swapped:', k)
if 'Pixelify' not in s or 'Silkscreen' not in s:
    s = s.replace('</head>', '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Silkscreen&display=swap">' + nl + '</head>', 1)
    print('fonts link added')

# 3. header: the Crossing key becomes the mint key
s, k = re.subn(r'<a class="cx-key"[^>]*>.*?</a>', f'<a class="rv-key" href="{OS}" target="_blank" rel="noopener">Mint · 0.0015 ETH</a>', s, flags=re.S); assert k == 1, f'header key ({k})'

# 4. share texts (soft: report what changed)
soft = [
  (r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*(")', r'\1They look back · Weird Cats\2'),
  (r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*(")', r'\1The Weird Cats are revealed. Pixel cats on Robinhood Chain that turn their heads to follow your cursor.\2'),
  (r'(<meta name="description" content=")[^"]*(")', r'\1The Weird Cats are revealed. Pixel cats on Robinhood Chain that turn their heads to follow your cursor.\2'),
]
for pat, rep in soft:
    s, k = re.subn(pat, rep, s); print('meta', pat[:40], '->', k)
assert '2,022' not in s, '2,022 on the page'

f = OUT / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8', newline='')
for p in ['reveal-home.css', 'reveal-home.js', 'assets/reveal-home/wall.webp']:
    (OUT / p).parent.mkdir(parents=True, exist_ok=True); shutil.copy(H / 'public_html' / p, OUT / p)
print('ok, makers', 'ON' if MAKERS else 'off', *[str(p.relative_to(OUT)) for p in sorted(OUT.rglob('*')) if p.is_file()], sep='\n  ')
