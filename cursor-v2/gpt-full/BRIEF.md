# Weird Cursor, full GPT sprite set (Beanie, Rusty, Glitch)

Netto approved the pilot style (12-25 09:53 UTC). Now make the full set with STRONGER, clearly readable poses.

## Inputs
- image 1: `../gpt-pilot/guides/<cat>-canon.png` (identity lock: colours, eyes, mouth, hat, collar, tail; nothing added).
- image 2: `../gpt-pilot/out/<cat>-idle.png` (approved style and cat size: match its pixel size, outline and fringe).
- No rig pose guides this time: the poses are described in words below, frame by frame.

## Output format (same as pilot)
1024x512 PNG, 4 columns x 2 rows of 256x256 cells, frames 1-8 left to right, top row first. Pure white background (#FFFFFF), one cat per cell, SAME cat size and SAME ground line in every cell, cat centred horizontally in its cell. No text, no grid lines, no ground shadow. Save to `out/<cat>-<clip>-<view>.png` (raw to `out/raw/`).

## Prompt template
"Pixel art animation sprite sheet of <CAT>, exactly the cat in image 1, drawn in the exact style, pixel size and cat size of image 2. 8 frames on a 4x2 grid of equal square cells, frame order left to right, top row first. View: <VIEW>. Animation: <CLIP TEXT>. Poses must be BIG and clearly different from frame to frame, readable at small size. ANATOMY: exactly one tail and exactly four legs in every frame, no extra limbs. Same cat size and same ground line in every cell. Crisp pixel art, thick black outline, thin red, blue and green glitch fringe like image 1, flat colours. Pure white background, no grid lines, no text, no shadow."

## Cats
- beanie: black cat, red ribbed beanie, pink sleepy left eye, yellow sleepy right eye, white zigzag teeth.
- rusty: orange striped cat, red beanie, black X eye and yellow spiral eye, stitched mouth, blue collar with yellow tag (as canon).
- glitch: white cat, black X eye, cyan spiral eye, stitched black mouth, spiked black collar, brown-tipped tail (as canon).

## Views
Directional clips (idle, walk, run) get 5 views; the app mirrors them for the left side:
- `s`  : facing the viewer (front).
- `se` : three-quarter view, body turned toward the lower right.
- `e`  : full side view facing right (profile).
- `ne` : three-quarter BACK view, walking away toward the upper right (we see the back of the head/hat and the tail, a bit of one cheek).
- `n`  : back view, walking away from the viewer (back of the hat/head, tail up).
All other clips: one view, `se` (three-quarter toward the lower right).

## Clips (8 frames each)
- idle (s, se, e, ne, n): standing on four paws, slow breathing (body rises 1 px on 3-4 and 7-8), tail sways side to side in a big arc, one slow blink on frame 6.
- walk (s, se, e, ne, n): full 4-leg walk cycle, legs clearly apart: diagonal pairs swap, front paw lifted high on 1 and 5, body bobs up on passing frames 3 and 7, tail up and swinging opposite to the head bob.
- run (s, se, e, ne, n): gallop: 1 gathered (all paws under body), 2-3 front paws reach far forward, 4 fully stretched in the air (no paw touching ground), 5 front paws land, 6-7 back paws swing past the front, 8 gathered. Ears back, tail straight out behind.
- sit: 1-2 stand, 3 hips go down, 4 seated (front legs straight, tail wrapped around the paws), 5-8 seated, slow blink on 6, tail tip flicks on 8.
- lieDown: 1 seated, 2-3 front paws slide forward, 4-5 chest down (loaf), 6-8 lying flat, chin on front paws, tail curled around body.
- sleep: curled up in a ball, eyes closed, nose in tail, body swells slowly (breathing) over 8 frames; a tiny "z" pixel bubble on 4-8 is OK (no letters otherwise).
- wakeUp: 1 curled asleep, 2 eyes open, 3 head lifts, 4 big yawn (mouth wide), 5-6 front legs push up, 7 big back stretch (butt up, front low), 8 standing.
- leftPaw: 1 crouch, 2 weight back, 3 front paw (the one nearer the viewer) raised high from the SHOULDER, 4 slams down hard forward, 5 paw flat on ground with small white impact pixels, 6 lifts, 7-8 back to stand.
- bothPaws: 1 crouch, 2 rears up on hind legs, 3 both front paws high above head, 4 both paws slam down, 5 impact pixels, 6 bounce up, 7-8 stand.
- spinFall: dizzy: 1 stand, 2-3 wobble, 4 spins (motion lines), 5 tips over, 6 on its back with paws up, 7 tiny stars/spirals over head, 8 still on back, tongue out.
- purrTurn: happy: eyes closed in happy arcs, turns in a small circle on the spot (1 se, 2 e, 3 ne, 4 n, 5 nw-ish, 6 w-ish back, 7 s, 8 se), small heart pixel above head on 7-8.
- meow: 1 stand, 2 head up, 3 mouth opens wide, 4-5 MEOW (mouth widest, a small white speech bubble with three dots), 6 mouth closes, 7-8 stand, tail flick.
- roll: rolls over sideways: 1 lies down, 2 on side, 3 on back with all paws in the air, 4 other side, 5 back up on belly, 6-7 wriggle on back again, 8 lies on belly.
- signature (one per cat, keep the pilot idea but stronger):
  - beanie-hatPull: pulls the beanie down over the eyes with one front paw (3-4 eyes hidden, only the hat and teeth), wobbles blind (5-6), pushes it back up (7-8).
  - rusty-cupKnock: small white mug beside it on the ground, 1-2 stares at mug, 3 paw reaches, 4 pushes, 5 mug tips, 6 mug falls and spills (small blue splash), 7 looks at viewer innocently, 8 sits proud.
  - glitch-glitchTp: 1-2 normal, 3 RGB split (red/blue copies offset), 4 broken into horizontal glitch slices, 5 almost gone (few coloured pixels), 6 empty cell, 7 reappears as slices, 8 whole again.

Total per cat: 15 directional sheets + 11 single = 26 sheets. Order: beanie all, then rusty, then glitch.
1 take each; a 2nd take only if anatomy (one tail, four legs) or canon breaks, or poses are too timid.
