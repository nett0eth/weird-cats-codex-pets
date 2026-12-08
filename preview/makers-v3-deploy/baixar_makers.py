# Weird Cats makers v3: download the page into stage/public_html/make (run from this folder: py baixar_makers.py)
# Code: commit b429f607 (preview/makers-v3), art: commit 64da8d1 (reveal-1011/images, 1011 PNGs) into make/_art (blocked by .htaccess).
import hashlib, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
RAW = 'https://raw.githubusercontent.com/nett0eth/weird-cats-codex-pets/'
CODE = 'b429f607b965f7ee142c4c85dbe79748b2e73f7c'
ART = '64da8d1eaba2f3018f61ef705598c56da0625247'
OUT = os.path.join('stage', 'public_html', 'make')
FILES = [
    ('_art/.htaccess', '1581faf462f67052c23dee5420cf8c329d6159b54ac433b4eed97a74f3e9ab51'),
    ('api/.htaccess', '09587d7e1c31fc46ca1487aa47bba03785c26afdabf91138e485e0efbec1a1ee'),
    ('api/keccak.php', '1ad6aa8dfd0ed1a9c599e018cb8d93eea1c8bdd8af97c3d2a7d3f56921039407'),
    ('api/makers.php', '4c26a0c7d36e028867a56d7e3d6ed0b0bf130c6c0c732ba9af405e548fb01a2b'),
    ('assets/icon.png', 'ead351b5aada71be050506bc0650459a1fe35cb9bb83aed1cb872106943a6e13'),
    ('assets/logo-top.webp', 'cd49b59b88bc83cb8b4abe332730c67cce599387529baf11e1c487b52e3824ec'),
    ('assets/logo.png', '32760b220ee3b9de958fd5748d6fd3de77eb47ae3ea711a82a9b5f21c415d263'),
    ('assets/pets/beanie-think.png', '8bec778d861f164c299d26ba1f18871b6892f8a8c33a34058d08bb2ed7e4d62b'),
    ('assets/pets/beanie.png', 'e924a3be133d024b120ff8a5245f9ffaff0cd7b68e86bb931a87f7ba07285c79'),
    ('assets/pets/glitch-think.png', '947b3d460a918eb433d745c4799c97c90fe39dd34e873af1d73e0054a935038b'),
    ('assets/pets/glitch.png', 'dbe0e8b9b8c9550516c86aa7f19f42885eddd8701ddec47b7aafa4bb9e874f4f'),
    ('assets/pets/lucky-think.png', 'c733bf395f3c3f6de0b18051b832a7cd8c1f94c61c5278cc22799941b1d0a506'),
    ('assets/pets/lucky.png', '9e45f5d34c019e44abc4a390f33b585bc027284bff051b08869efd130d1bee81'),
    ('assets/pets/smoke-think.png', 'c2c6aa3c3d99937f5e3da8bf5ec9883803208e9a7581a4e69de02881d961fbbd'),
    ('assets/pets/smoke.png', '141c8208d7704b0635d134c3c5b8ceeaeb93937544ad6c4e7027aa5c825b5bcd'),
    ('assets/stages/100x-lever.png', '3017f7b6e8f3398cfb57507b36134a740f19f93e74c3973382ee60d0b557cac3'),
    ('assets/stages/bedroom-3am.png', '88494e99e030b73290b8c2381f3d9c20751059f612ec3bbb77b82b9e63a7373e'),
    ('assets/stages/birthday.png', '5ed624cdd3f1388a5ecf0dd93fcedb7fe42f985fb8f2c3445b4f325146904451'),
    ('assets/stages/coin-pile.png', 'f2055fd30786c0dd39d07f98b8b78802b00f05518c4459663ea930856e880503'),
    ('assets/stages/cucumber.png', 'dbd52905f85d663c44d5be896f450f85c3556c8a0e07a5eb95c451d546fedcf6'),
    ('assets/stages/disco-stage.png', 'af3a107594dfe81d7563dec0e5d89860c32569c91bf2a6317671087a473e2665'),
    ('assets/stages/fancy-dinner.png', 'e6fd0484c46f0f86d38f80b6a5612d69825488aac30221652df275a687b0f2f5'),
    ('assets/stages/fridge-3am.png', '2245364fed5a42d38850e087c9ed1fd3bc2355168c5082cc1d4e726b1cd4b7a3'),
    ('assets/stages/glass.png', '9669aa9a18cf407940d2cc237cabee86b84f33789c6510b503c1d8b9fac6c244'),
    ('assets/stages/keyboard.png', '3a8d493a7aa8cdeab62992f8022d70e6e7821f33328a7f18ba62a73f60320fde'),
    ('assets/stages/on-fire.png', '55da7e199a5017e99f5bf288ce7f1b6edf2d018c4adea0982ceea7098053e4a0'),
    ('assets/stages/the-box.png', 'c4d98c3e6d34172671ca7cdcf6f95e8f09532c4fbdcd15876db6d21bb2bff789'),
    ('assets/thumbs/stage-100x-lever.webp', 'c64e68bae9e8025860e43269ed0db599a03011ef582374addb0197409b9f7924'),
    ('assets/thumbs/stage-bedroom-3am.webp', '91ad3d5fda747a308cea7347a5b201108ef65b3e0bc5f7aae2582dbb672ca103'),
    ('assets/thumbs/stage-birthday.webp', 'a3f647848ce1c4d6d9630c1d2da8cc6d11050eb76916e222e658af6bcffaf8b3'),
    ('assets/thumbs/stage-coin-pile.webp', '53ebe6300ba961c2342042e291b8e442cc567c8c0332a5776c612228610b80b5'),
    ('assets/thumbs/stage-cucumber.webp', '1445ffb0d9893260e5fe03e5afd5ff12bf36442f4ae4a833c13bf88a51444db4'),
    ('assets/thumbs/stage-disco-stage.webp', '30d96c685f0d7781171a13c7f168173da1ddc8b5334c5e4ad51385686ca486a6'),
    ('assets/thumbs/stage-fancy-dinner.webp', 'ffa424f9ce83c6e8078a1ce677b0ea653998a9651321f0dbc35610d1b9194caa'),
    ('assets/thumbs/stage-fridge-3am.webp', '2c93ac07bbd3978886cf16915def3bc1f843cde5de44e25357aaa80a445a8738'),
    ('assets/thumbs/stage-glass.webp', 'bef4c6d3f4253d2ad22bd20460e1cbf00cde8f8f211022920f90aa62cb870c5e'),
    ('assets/thumbs/stage-keyboard.webp', '7f074394e0f34d6a55bcf36d3f465c510fcaff5ab32d581414df1654eafdac69'),
    ('assets/thumbs/stage-on-fire.webp', 'c9ecc0b065a3eb2cf81aacbd622ac0b6d137fb888353f4d27c43a20f16b20ddf'),
    ('assets/thumbs/stage-the-box.webp', '4cffac8d4d67bd6e355102870ef7f7c72f7b4dfab203456ed83406252f056e51'),
    ('index.html', '7d7263b1b63b2137c0375f91b01a860548adb749496339f3f5fb422799c69ca7'),
    ('makers-data.js', '5ae7c6d30ca4380896e00ca7d05a8645f20256b8ba133f7344203e0ee2427f09'),
    ('makers.css', 'c31f9bdeabee0aadcf574f09c16f0d53673fd8ed06d40aa4c574c55ba5179461'),
    ('makers.js', 'feba83b7b62a60971f5ea12d7192fc35c1f7e7a0713c9ebb4c6954ef2547db66')
]
def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return r.read()
        except Exception as e:
            err = e
    raise SystemExit(f'FAIL {url}: {err}')
def code(item):
    path, sha = item
    b = get(RAW + CODE + '/preview/makers-v3/' + path)
    assert hashlib.sha256(b).hexdigest() == sha, 'sha256 mismatch ' + path
    dst = os.path.join(OUT, *path.split('/')); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(b)
def art(i):
    b = get(RAW + ART + f'/reveal-1011/images/{i}.png')
    assert b[:8] == b'\x89PNG\r\n\x1a\n', f'not a png {i}'
    open(os.path.join(OUT, '_art', f'{i}.png'), 'wb').write(b)
with ThreadPoolExecutor(8) as ex: list(ex.map(code, FILES))
os.makedirs(os.path.join(OUT, '_art'), exist_ok=True)
with ThreadPoolExecutor(8) as ex: list(ex.map(art, range(1, 1012)))
n = len([f for f in os.listdir(os.path.join(OUT, '_art')) if f.endswith('.png')])
assert n == 1011, n
assert "demo: false" in open(os.path.join(OUT, 'index.html'), encoding='utf-8').read()
print(f'OK: {len(FILES)} code files + {n} art PNGs in {OUT}')
print('Upload the whole make/ folder (including _art/.htaccess and api/.htaccess) to public_html/make/.')
print('Then test: https://weirdcats.xyz/make/api/makers.php?a=ping  (must show ok + block)')
print('and: https://weirdcats.xyz/make/_art/1.png  (must be 403 Forbidden)')
