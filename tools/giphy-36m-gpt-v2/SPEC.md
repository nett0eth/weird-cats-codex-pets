# Weird Cats: 36M+ GIPHY milestone GIF "ALL ON 36" (roulette) - keyframes (spec)

Same quality standard and CANON LOCK method as batch 27 (the client's approved standard). You make the work named in your
task. Work ONLY inside your own subfolder of `D:\Downloads\WeirdCats_36M_v2\`. Never write anywhere else.

## The story (4 keyframes, same scene, same camera, same two cats in the same places)
A cosy-moody pixel-art CASINO CORNER at night. A roulette table with green felt and a big ROULETTE WHEEL in the lower centre;
a small wall-mounted LED NUMBER BOARD with warm bulbs on the wall above the table. Two canonical Weird Cats sit at the table:
- LEFT: canon_6 (orange cat, red beanie covering BOTH ears, X eye + yellow eye on the same sides as canon, blue collar). AURA: Radioactive.
- RIGHT: canon_2 (cream/siamese cat with red-and-cyan 3D glasses as in canon, brown ears/mask as in canon). AURA: Electric.
1. KF1 "FLICK": cat 6 flicks the white ball into the spinning wheel with one stubby paw (motion lines on the wheel), excited
   grin; cat 2 watches the ball, eager. Board shows "17" in red.
2. KF2 "ZERO": the ball sits in the GREEN 0 pocket; board shows "0" in green; both cats panic: wide eyes, open mouths, sweat drops.
3. KF3 "SMACK": cat 2 slams the table edge with both paws (impact lines), the ball jumps out of the 0 pocket in a high arc toward
   a RED pocket; cat 6 stares at the ball, shocked hope. Board shows "36" in red.
4. KF4 "36M+": a BIG GOLD CASINO CHIP rises out of the wheel, face-on, glowing, with "36M+" big and "GIPHY" smaller on it; board
   shows "36" in gold; both cats celebrate (arms up, huge happy grins, eyes closed happy or sparkling), gold sparkles and confetti.

## Composition (all 4 identical layout, 1024x1024)
- TOP 32% of the frame (y 0-330) must be calm dark wall with NO props, NO board, NO lamps: code adds the big standard title
  "36M+" + "VIEWS ON GIPHY" there later, and the site logo top-left. Nothing important in the top-left corner.
- LED board: centred, about y 345-450, small (about 26% of frame width).
- Table + wheel: wheel centre around x 512, y 690; the wheel seen from a high front angle (an ellipse), pockets clearly red /
  black with one green 0, gold frets, wooden rim, gold centre turret.
- Cats: cat 6 bottom-left, cat 2 bottom-right, each about 40-45% of frame height, sitting at/behind the table edges, faces
  fully visible and clear of the wheel. In KF4 the chip (about 34% of frame width) floats above the wheel, centre around y 520,
  between the cats, below the top title zone.

## Character (from batch 27, mandatory)
- Use the canonical cats `_shared\canon_6.png` and `_shared\canon_2.png`. Keep identity: fur colours and pattern, which eye is X /
  which is coloured and on the SAME SIDES as canon, ears, collar, beanie, 3D glasses (red and cyan lenses on the same sides as canon).
- Expression may change (eyelids, pupils, small brows, mouth, sweat drops); IDENTITY may not.
- Body: chibi SITTING-CAT silhouette from the collection: huge round head (55-60% of height), pointed ears, compact body, stubby
  round paws (never human fingers), curled tail. Paws may touch the ball / table. NO clothes. NO cigars/cigarettes/smoke.
  Beanie covers BOTH ears. Cats never talk: no speech bubbles. "!" marks and sweat drops are fine.
- AURA: 1-art-pixel coloured fringe around each cat silhouette (colours per `_shared\auras_sheet.png`):
  Radioactive #C8F808/#08F8F8/#08F808/#08F8F8 (left/right/top/bottom), Electric #08E8F8/#A8F808/#08F8F8/#B8F808.
  Apply in code around each cat's OWN outline (mask = region enclosed by the cat's thick black outline). Never fill holes,
  closing or convex hull: the background gap between body and curled tail stays untouched background.
- Pixel art like the collection: thick black outline, flat colours, crisp square pixels, chunky pixel size like the canon PNGs
  (800 px canon = 100x100 grid, so roughly 8-10 px blocks at 1024). No blur, no smoothing.

## CANON LOCK (mandatory)
1. Generate the SCENE ONLY first (no cats): `scene_bg.png` 1024x1024 (casino corner, table, wheel in the empty state with the
   ball NOT yet visible, blank LED board, top 32% calm). Look at `_shared\approved_examples\` first for quality and pixel size only.
2. In code paste canon_6 and canon_2 (alpha) with NEAREST at an integer-ish scale where the layout says. Save `composite_base.png`.
3. Each keyframe is a GPT IMAGE EDIT of the base (KF1 from composite_base; KF2-KF4 from the approved KF1 clean image) with both
   canon PNGs attached as references: "these exact Weird Cats characters, same fur colours and markings, same eye symbols and
   colours on the same sides, same ears, same beanie / glasses / collar; keep EXACTLY head shape, ear shape, body proportions,
   pixel size; only change: <expression / paws / props of this keyframe>". Small changes, never a redraw.
4. Save `canon_compare.png` (canon PNGs left, your cat crops right, same scale) and check identity; reject drifted images into
   `rejected/` and redo. Write the checklist in NOTES.md (Portuguese, short).

## Palette and text
- NEVER purple / violet / lavender / magenta / pink-dominant anything (client rule). Navy, charcoal #0c0d0f, deep green felt,
  warm wood, brick red, teal, gold. Check every image; fix with an edit if purple shows up.
- Text ONLY: board numbers named per keyframe, and on the KF4 chip "36M+" and "GIPHY", spelled exactly. No other letters, no
  logos, no brands, no gibberish. If GPT garbles a word, fix it with an edit.
- Ask for art WITHOUT logo/watermark/caption. If GPT bakes a logo in, remove it with an edit.

## Outputs per keyframe folder
`kf_<n>.png` (1024x1024, clean art with auras, NO title, NO logo), `canon_compare.png`, `NOTES.md`; plus in kf1 also
`scene_bg.png`, `composite_base.png`. Tools: ffmpeg `C:\ffmpeg\bin\ffmpeg.exe`; Python `py` (Pillow, numpy, scipy).
Code must NEVER draw, rotate, warp or cut-and-reattach the cats' bodies. RESUME: reuse good work already in your folder.
