# 36M+ GIPHY views GIF "ALL ON 36" v2 - batch-27 GPT standard.
# All scene + cat art is GPT-6.3 Astra (canon lock, canon 6 left / canon 2 right, auras): 4 approved keyframes + 4 extra
# poses in art/. Code only orders / holds frames, whole-frame shake and flashes, a crossfade back to the start, confetti
# and sparkle particles, the milestone-standard title 36M+ + VIEWS ON GIPHY, the new site logo and the depurple pass.
# 144 frames at 15 fps (9.6 s loop), same beats as ../giphy-36m/compose36.py.
import math, os, shutil, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/art/'
sys.path.insert(0, HERE + '/../giphy-36m')
import compose36 as c6
from compose36 import W, N, TITLE0, TITLE_DONE, TITLE_OUT, YEL, WHT, CAPI, CAP_Y, MARK, SPK_T, confetti, spark, depurple, encode, contact
c3 = c6.c3

ART_FILES = dict(kf1='kf_1.png', spin='pose_spin.png', kf2='kf_2.png', panic='pose_panic.png', kf3='kf_3.png',
                 land='pose_land.png', kf4='kf_4.png', party='pose_party.png')
IM = {k: Image.open(ART + f).convert('RGBA').resize((W, W), Image.NEAREST) for k, f in ART_FILES.items()}

# ---------------- timeline ----------------
FLICK, DROP, SMACK, LAND, REVEAL = 0, 40, 64, 72, 76
BACK = (136, 140)                                   # crossfade chip scene -> KF1 (loop seam)
def art(t):
    if t < DROP: return ('kf1', 'spin')[((t + 2) // 6) % 2] if t >= 8 else 'kf1'
    if t < SMACK: return 'kf2' if t < 48 or 54 <= t < 58 else 'panic'
    if t < LAND: return 'kf3'
    if t < REVEAL: return 'land'
    if t < BACK[0]: return 'kf4' if ((t - REVEAL) // 6) % 2 == 0 else 'party'
    return 'kf4'

def render(t):
    fr = IM[art(t)].copy()
    if BACK[0] <= t < BACK[1]: fr = Image.blend(fr, IM['kf1'], (t - BACK[0] + 1) / (BACK[1] - BACK[0] + 1))
    elif t >= BACK[1]: fr = IM['kf1'].copy()
    if REVEAL <= t < 132:
        for i in range(8):                          # twinkles around the chip
            ph = (t - REVEAL + i * 3) % 10
            sx = [330, 694][i % 2]; sy = 470 + (i // 2) * 60
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
        confetti(fr, t - REVEAL)
    if TITLE0 <= t < TITLE_OUT: c3.title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: c3.title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in SPK_T:
        q_ = t - p['s']
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    sh = (0, 0)
    if 0 <= t - FLICK < 3: sh = ((0, 5), (2, -2), (0, 1))[t - FLICK]
    if 0 <= t - DROP < 4: sh = ((0, 8), (5, -4), (-3, 2), (1, 0))[t - DROP]
    if 0 <= t - SMACK < 7: sh = ((18, -8), (-14, 6), (11, -4), (-8, 3), (6, -2), (-3, 1), (1, 0))[t - SMACK]
    if 0 <= t - LAND < 3: sh = ((0, 6), (3, -2), (0, 1))[t - LAND]
    if 0 <= t - TITLE_DONE < 4: sh = ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE]
    if sh != (0, 0): fr = Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1)))
    fl = {SMACK: .3, SMACK + 1: .12, LAND: .25, LAND + 1: .08, REVEAL: .45, REVEAL + 1: .2, REVEAL + 2: .06,
          TITLE_DONE: .4, TITLE_DONE + 1: .18, TITLE_DONE + 2: .06}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

KEY = [0, 10, 22, 34, 41, 50, 60, 65, 73, 77, 88, 96, 110, 126, 138, 142]
if __name__ == '__main__':
    O = HERE + '/out'; os.makedirs(O, exist_ok=True); B = O + '/weirdcats-36m-roulette-v2'
    if len(sys.argv) > 1 and sys.argv[1] == 'contact':
        contact(KEY, O + '/contact.png', render); sys.exit()
    fd = HERE + '/frames'
    if not os.environ.get('ENC'):
        shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
        for t in range(N): render(t).save(f'{fd}/{t:03d}.png')
    encode(fd, B + '-1024.gif', 1024, int(os.environ.get('MC1', 128)))
    encode(fd, B + '-x.gif', 720, int(os.environ.get('MC2', 96)))
    encode(fd, B + '-x640.gif', 640, int(os.environ.get('MC3', 80)))
    contact(KEY, B + '-contact.png', lambda f: Image.open(f'{fd}/{f:03d}.png'))
    for f in sorted(os.listdir(O)):
        if f.endswith('.gif'): print(f, round(os.path.getsize(O + '/' + f) / 1e6, 2), 'MB')
