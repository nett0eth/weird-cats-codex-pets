# Downloads the reveal-home package from the pinned commit and checks every file (sha256).
# Usage (PC, inside a new folder e.g. D:\Claude Code\weirdcats-reveal-home):  py baixar.py
import hashlib, pathlib, urllib.request
C = 'b8f7b3581a459b060027541e836c4a772faa1def'
BASE = f'https://raw.githubusercontent.com/nett0eth/weird-cats-codex-pets/{C}/preview/reveal-home/'
FILES = {
 'aplicar.py': '551e77efa9b00446ed944d70733496bfe5f12de885c2f28fb2ef00d7b751efaf',
 'reveal-section.html': 'd83dc2c6b06b16e08f369f4cb1deefbc00bd93f6f87d77bc1c339fabab5ffc08',
 'public_html/reveal-home.css': 'f651c8ce15e6fbd021c627dff158d18d200e61ffd9f432eda8920de62bb80903',
 'public_html/reveal-home.js': '81cacad67e4574efc49409fee76d799600d2b4149e4bcdec04ac937a78a30009',
 'public_html/assets/reveal-home/wall.webp': 'a64dc42f4adf5ab62f1f4da11427a03e4aa13332cac26fb96d812eff55f5cd87',
}
H = pathlib.Path(__file__).parent
for f, h in FILES.items():
    b = urllib.request.urlopen(BASE + f, timeout=60).read()
    assert hashlib.sha256(b).hexdigest() == h, f'sha256 mismatch: {f}'
    p = H / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b); print('ok', f, len(b))
print('all files ok. Next: put the live home in live/index.html, then py aplicar.py')
