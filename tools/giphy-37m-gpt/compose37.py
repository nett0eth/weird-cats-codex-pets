# 37M+ GIPHY views GIF "RUNNING A FEVER" - batch-27 GPT standard, same method as ../giphy-36m-gpt-v2/compose36v2.py.
# All scene + cat art is GPT-6.3 Astra (canon lock, canon 9 left / Golden, canon 18 right / Inferno): 8 approved
# keyframes in art/. Code only orders / holds the poses, whole-frame hops and shakes, flashes, crossfades, confetti and
# sparkle particles, the milestone-standard title 37M+ + VIEWS ON GIPHY, the site logo and the depurple pass.
# 144 frames at 15 fps (9.6 s loop): calm 36.0 -> tap -> mercury rises -> overheat shake -> POP 37M+ badge ->
# cheer / party -> cool-down 36.0 -> crossfade to the first frame.
import math, os, shutil, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/art/'
sys.path.insert(0, HERE + '/../giphy-36m')
import compose36 as c6
from compose36 import W, N, YEL, WHT, RED, CAPI, MARK, confetti, spark, depurple, encode, contact
c3 = c6.c3
c3.TITLE = c3.title('37M+', 25); c3.NSTRIP = math.ceil(c3.TITLE.width / c3.STRIP)
TITLE_Y = 44 + c3.TITLE.height // 2; CAP_Y = TITLE_Y + c3.TITLE.height // 2 + CAPI.height // 2 - 30

IM = {k: Image.open(ART + f'kf_{k}.png').convert('RGBA').resize((W, W), Image.NEAREST) for k in range(1, 9)}

# ---------------- timeline ----------------
TAP, RISE, OVER, POP, PARTY, COOL, BACK = 18, 32, 48, 68, 80, 124, 138
TITLE0 = 72; TITLE_DONE = TITLE0 + int((c3.NSTRIP - 1) * .35) + 2; TITLE_OUT = 124
TAPS = (TAP, 26)
SWAPS = [TAP, 26, RISE, OVER, PARTY]                 # small hop on pose swaps
def art(t):
    if t < TAP: return 1
    if t < RISE: return 2 if t < 23 or t >= 26 else 1
    if t < OVER: return 3
    if t < POP: return 4
    if t < PARTY: return 5
    if t < COOL: return 6 if ((t - PARTY) // 6) % 2 == 0 else 7
    return 8

def roll(fr, sh): return Image.fromarray(np.roll(np.asarray(fr), (sh[1], sh[0]), (0, 1))) if sh != (0, 0) else fr

def render(t):
    fr = IM[art(t)].copy()
    if COOL <= t < COOL + 4: fr = Image.blend(IM[7 if ((COOL - 1 - PARTY) // 6) % 2 else 6], fr, (t - COOL + 1) / 5)
    if t >= BACK: fr = Image.blend(fr, IM[1], (t - BACK + 1) / (N - BACK + 1))
    # art-only motion (logo stays put)
    sh = (0, 0)
    for s in SWAPS:
        if 0 <= t - s < 3: sh = ((0, -8), (0, 3), (0, -1))[t - s]
    for s in TAPS:
        if 0 <= t - s < 3: sh = ((4, 0), (-3, 0), (1, 0))[t - s]
    if OVER <= t < POP:                              # overheat: jitter grows toward the pop
        a = 2 + int(6 * (t - OVER) / (POP - OVER))
        sh = ((a, -a // 2), (-a, a // 2), (a // 2, a), (-a // 2, -a))[t % 4]
    if 0 <= t - POP < 7: sh = ((0, 16), (12, -8), (-10, 6), (7, -4), (-5, 2), (3, -1), (1, 0))[t - POP]
    fr = roll(fr, sh)
    if POP <= t < COOL:
        for i in range(8):                           # twinkles around the badge
            ph = (t - POP + i * 3) % 10
            sx = [342, 682][i % 2]; sy = 410 + (i // 2) * 52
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
    fl = {POP: .6, POP + 1: .28, POP + 2: .1, TITLE_DONE: .35, TITLE_DONE + 1: .15, TITLE_DONE + 2: .05, COOL: .15}.get(t)
    if fl: fr = Image.blend(fr, Image.new('RGBA', fr.size, (255, 250, 225, 255)), fl)
    return depurple(fr.convert('RGB'))

KEY = [0, 12, 19, 27, 38, 52, 64, 68, 72, 84, 92, 104, 118, 128, 136, 141]
if __name__ == '__main__':
    O = HERE + '/out'; os.makedirs(O, exist_ok=True); B = O + '/weirdcats-37m-fever'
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
