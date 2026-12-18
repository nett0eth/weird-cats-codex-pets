# 38M+ GIPHY views GIF "NINJA CAT 38M" - batch-27 GPT standard, same method and title block as ../giphy-37m-gpt/compose37.py.
# All scene + cat art is GPT-6.3 Astra (canon lock, canon 7 / RGB Classic): 8 approved keyframes in art/.
# Code only orders / holds the poses, hard cuts with a short black blink (like the original ninja-cat video), whole-frame
# hops and shakes, flashes, confetti and sparkle particles, the traditional milestone title 38M+ + VIEWS ON GIPHY,
# the site logo and the depurple pass.
# 144 frames at 15 fps (9.6 s loop): empty room -> far 35M -> closer 36M -> closer 37M -> very close 37M ->
# in the lens 38M -> BURST 38M+ badge -> party -> hard cut back to the empty room (= frame 0).
import math, os, shutil, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/art/'
sys.path.insert(0, HERE + '/../giphy-36m')
import compose36 as c6
from compose36 import W, N, YEL, WHT, RED, CAPI, MARK, confetti, spark, depurple, encode, contact
c3 = c6.c3
c3.TITLE = c3.title('38M+', 25); c3.NSTRIP = math.ceil(c3.TITLE.width / c3.STRIP)
TITLE_Y = 44 + c3.TITLE.height // 2; CAP_Y = TITLE_Y + c3.TITLE.height // 2 + CAPI.height // 2 - 30

IM = {k: Image.open(ART + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 9)}

# ---------------- timeline ----------------
CUTS = [10, 26, 42, 57, 71]                          # hard cuts: far, 36M, 37M, very close, in the lens
POP, PARTY, BACK = 88, 100, 136
TITLE0 = 91; TITLE_DONE = TITLE0 + int((c3.NSTRIP - 1) * .35) + 2; TITLE_OUT = 126
def art(t):
    if t < CUTS[0] or t >= BACK: return 8            # empty room (loop seam)
    for i, c in enumerate(CUTS[1:]):
        if t < c: return i + 1                       # 1..4
    if t < POP: return 5
    if t < PARTY: return 6
    return 7 if ((t - PARTY) // 5) % 2 == 0 else 6

def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr

def render(t):
    fr = IM[art(t)].copy()
    sh = (0, 0)
    if 0 <= t - POP < 7: sh = ((0, 16), (12, -8), (-10, 6), (7, -4), (-5, 2), (3, -1), (1, 0))[t - POP]
    if PARTY <= t < BACK and (t - PARTY) % 5 == 0: sh = (0, -8)
    if PARTY <= t < BACK and (t - PARTY) % 5 == 1: sh = (0, 3)
    fr = roll(fr, sh)
    if POP <= t < BACK:
        for i in range(8):                           # twinkles around the badge
            ph = (t - POP + i * 3) % 10
            sx = [330, 694][i % 2]; sy = 380 + (i // 2) * 48
            if ph < 6: spark(fr, sx, sy, [.4, .6, .8, .8, .6, .4][ph], [WHT, YEL][i % 2])
        confetti(fr, t - POP)
    if TITLE0 <= t < TITLE_OUT: c3.title_flip(fr, t - TITLE0)
    elif TITLE_OUT <= t < TITLE_OUT + 8: c3.title_flip(fr, t - TITLE_OUT, out=True)
    if TITLE_DONE + 2 <= t < TITLE_OUT + 2: fr.alpha_composite(CAPI, (W // 2 - CAPI.width // 2, CAP_Y - CAPI.height // 2))
    for p in c6.SPK_T:
        q_ = t - (p['s'] - c6.TITLE_DONE + TITLE_DONE)
        if 0 <= q_ < 8 and t < TITLE_OUT: spark(fr, int(p['x']), int(p['y']), [.4, .6, .8, 1, 1, .8, .6, .4][int(q_)], YEL)
    fr.alpha_composite(MARK, (20, 18))
    if 0 <= t - TITLE_DONE < 4: fr = roll(fr, ((0, 7), (4, -3), (-3, 2), (1, 0))[t - TITLE_DONE])
    if t in CUTS or t == BACK:                       # hard-cut blink (logo included, like a real cut)
        fr = Image.blend(fr, Image.new('RGBA', fr.size, (0, 0, 0, 255)), .8)
    fl = {POP: .6, POP + 1: .28, POP + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

KEY = [0, 12, 30, 46, 62, 78, 88, 92, 104, 112, 124, 140]
if __name__ == '__main__':
    O = HERE + '/out'; os.makedirs(O, exist_ok=True); B = O + '/weirdcats-38m-ninja'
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
