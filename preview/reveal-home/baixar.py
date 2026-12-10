# Downloads the reveal-home package from the pinned commit and checks every file (sha256).
# Usage (PC, inside a new folder e.g. D:\Claude Code\weirdcats-reveal-home):  py baixar.py
import hashlib, pathlib, urllib.request
C = 'e5954875b8bf6d0c221f9e0e491df9dfd4ee3b10'
BASE = f'https://raw.githubusercontent.com/nett0eth/weird-cats-codex-pets/{C}/preview/reveal-home/'
FILES = {
 'aplicar.py': '77730460eedd2d741f4ee7560fd0a50edbde9dd068c3f7be1457c7a72a9115ea',
 'reveal-section.html': '98333b7684de44908a2ecc24e5edef4c223cb441653b78077e5d1cb039d5090f',
 'public_html/reveal-home.css': '9982cfc31c99295e69e00ea848790b717d3c4cb10acba3af8d48d09073964921',
 'public_html/reveal-home.js': '7b19a24f2c89daf89d3428f5f50dca8cd56ad6bde9e08f06484442eee42e47c0',
 'public_html/assets/reveal-home/wall.webp': 'bccd197750b92c91e581adb41c2ee46893e2670b3096c5b9942017880bd26fbb',
}
H = pathlib.Path(__file__).parent
for f, h in FILES.items():
    b = urllib.request.urlopen(BASE + f, timeout=60).read()
    assert hashlib.sha256(b).hexdigest() == h, f'sha256 mismatch: {f}'
    p = H / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b); print('ok', f, len(b))
print('all files ok. Next: put the live home in live/index.html, then py aplicar.py')
