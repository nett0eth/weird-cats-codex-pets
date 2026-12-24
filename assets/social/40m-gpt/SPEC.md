# Weird Cats: 40M+ GIPHY milestone GIF "TREE TOPPER" - keyframes (spec)

A pixel-art recreation of the classic viral Christmas video: a cat climbs up INSIDE a decorated Christmas tree, branches
shake and baubles fall, it reaches the top, knocks the star off and sits up there in its place; the tree slowly leans and
topples over. A second cat on the floor watches in shock and backs away / covers its eyes. On the crash the climber lands
on its feet, and the star that flew off becomes a gold "40M+" seal. Same quality standard and CANON LOCK method as the
approved 36M v2 / 37M / 38M / 39M milestone GIFs (see `_shared\approved_examples\`; 39m_kf1/39m_kf8 = the latest approved
finish and pixel size). Phase 1 = keyframes only, NO animation.
You make the work named in your task. Work ONLY inside your own subfolder of the 40M working folder. Never write anywhere else.
Image generation/editing: GPT image model (full GPT scene). DISK SPACE IS TIGHT: keep at most 2 rejected images, save PNGs
optimized (Pillow optimize=True), never save intermediate copies you do not need.

## Camera and scene (ONE fixed camera for ALL keyframes, straight-on view of a living-room corner at night)
- Static camera at about 1 m height, looking straight at a cosy living room at night. Wooden floor along the bottom with a
  small round rug: floor line (wall/floor joint) at about y 760, floor area y 760-1024.
- CHRISTMAS TREE: a classic green fir tree in a simple red pot / wrapped base, standing on the floor slightly LEFT of centre:
  trunk base at x ~400, y ~930; the cone is about 380 px wide at the bottom (x ~210-590) and its tip is at about y 300.
  Warm multicolour fairy lights (warm white, gold, red, teal, green; NO purple, NO pink-dominant), red and gold baubles,
  a few candy canes. A big gold five-point STAR on the tip (about 70 px). Gaps between the branch tiers so a cat can be seen
  inside the tree.
- RIGHT side: a small armchair or a low sideboard against the wall at the far right (x ~780-1024), a couple of wrapped gifts
  under/near the tree (red and teal paper, gold ribbon). A dark window with a few snowflakes on the back wall right of centre
  is allowed (y 360-640). Free floor space on the right (x ~640-900) for cat B and for the tree to fall onto.
- Weird Cats night mood, NO purple: dark navy back wall, charcoal shadows (#0c0d0f), warm wooden floor, the tree lights as
  the main warm light, deep teal accents allowed. Calm, homely, readable.
- TOP-LEFT CORNER (x 0-300, y 0-220) always plain dark wall: code adds the site logo there. In the FINAL keyframe the top
  32% (y 0-330) must be calm dark wall with no props: code adds the title "40M+" + "VIEWS ON GIPHY" there. In the climbing
  keyframes only the tree tip, the star and the climbing cat may reach up into y 230-330.
- No text anywhere except "40M+" on the gold seal in the final keyframe.

## The cats (two canonical cats, sitting-cat chibi silhouettes)
- CAT A, the climber = canon_12 (`_shared\canon_12.png`): SIAMESE cat, cream/beige body, dark-brown face mask, brown ears with
  peach inner ears, a small gold/cream ring piercing on the ear on the viewer's RIGHT, PINK half-lidded eye on the viewer's LEFT,
  CYAN half-lidded eye on the viewer's RIGHT (both with a heavy flat upper lid, sleepy-grumpy), small black nose and mouth, the
  canon lime-GREEN drool from the mouth down the chest, brown tail. Keep the green drool (canon), never purple.
- CAT B, on the floor = canon_24 (`_shared\canon_24.png`): BROWN and WHITE cat (dark-brown head and back, white blaze down the
  face centre and white chest/muzzle), YELLOW concentric-ring hypno eye on the viewer's LEFT, CYAN half-lidded eye on the
  viewer's RIGHT, peach inner ears, lime-GREEN drool, brown tail with a WHITE tip. Sits on the floor on the RIGHT (x ~700-880,
  body bottom at y ~940), cat about 220-250 px tall.
- AURA (both cats): the aura baked in their canon PNGs (RGB Classic: left #FC0000, right #0004F4, top #0CB404, bottom #0CB404),
  1-art-pixel fringe around each cat silhouette. Apply it in code around each cat's OWN outline (mask = region enclosed by the
  cat's thick black outline). Never fill holes / closing / convex hull: background gaps between legs, body and tail stay
  background. Where the cat is partly hidden by branches, the aura follows only the visible outline. Check at full size.
- Body: chibi cats from the collection: huge round head (55-60% of height), pointed ears, compact body, stubby round paws (never
  human fingers; claws = tiny white claw pixels on the round paw), curled tail. NO clothes, NO hats, NO Santa hats, NO scarves,
  NO cigars/smoke, NEVER purple drips/goo. Cats never talk: no speech bubbles, no text near the cats.
- Cat A sitting size about 200-230 px tall (it must fit on the tree tip), same pixel block size as cat B.
- Faces always readable: in climbing poses the head may turn three-quarter, but both eyes stay visible and on the correct
  sides; never a cat seen only from behind.

## Keyframes (7, 1024x1024, same room, camera and light)
1. KF1 "TEMPTATION": the tree stands upright, lights on, star on top. Cat A sits on the floor at the tree's base on the LEFT of
   the pot (x ~120-300), head tilted up, staring at the star with determined eyes, tail up. Cat B sits on the floor on the
   right (x ~720), calm, facing the camera.
2. KF2 "CLIMBING": cat A is INSIDE the tree halfway up (head and front paws poking out between branches at about y 520-640,
   x ~330-470), hugging the trunk, branches around it bent and shaking, 2-3 baubles falling (mid-air) and one already on the
   floor. Tree still upright. Cat B looks up at the tree, ears back, worried.
3. KF3 "STAR OFF": cat A pops out of the very top of the tree, one stubby paw swatting the star: the star is flying off up-right
   (x ~620, y ~260, tilted). The tip bends under the cat. Cat B looks up, mouth open.
4. KF4 "TREE TOPPER": cat A SITS on the tree tip in the star's place, proud and smug, facing the camera, chin up (it is now the
   tree topper). The whole tree starts to lean a little to the RIGHT (about 8-10 degrees, pivoting on the pot). The star is
   gone off-frame. Cat B on the right has eyes wide, starting to step back.
5. KF5 "TIMBER": the tree leans strongly to the RIGHT (about 40-45 degrees), baubles and lights swinging, a few baubles
   falling; cat A still clings to the tip, eyes wide in surprise. Cat B has backed off to the far right (x ~820-980) and
   covers its eyes with its stubby front paws (both eyes still partly visible between the paws on the correct sides).
6. KF6 "CRASH": the tree lies on the floor, fallen to the right (tip toward x ~950, y ~880), pot tipped over, baubles
   scattered, a burst of pine needles and dust puffs (warm grey/white pixels). Cat A has landed ON ITS FEET on the floor in
   front of the fallen tree (x ~380-560), standing on four paws, calm, "nailed it" face. Cat B at the far right peeks
   between its paws, shocked.
7. KF7 "40M+ FINAL": same fallen-tree room; floating above the fallen tree at about x 512, y ~460 a big round GOLD SEAL / badge
   (gold rim with a pixel five-point star outline behind it, dark centre plate) reading "40M+" in chunky gold pixel digits,
   about 200 px wide, glowing with a gold radial shine and gold/white sparkles and a few confetti bits (gold, red, teal, white;
   NO purple/pink). Cat A sits upright in front of the fallen tree facing the camera, proud; cat B sits beside it on the
   right, facing the camera, relieved and happy. Top 32% calm dark wall (the glow may reach up to y ~360). This is the end
   card: code adds "40M+ / VIEWS ON GIPHY" and the logo on top later. The loop then cuts back to KF1.

## Character rules (mandatory)
- Keep identity: fur colours and pattern on the SAME sides as canon, which eye is which symbol / colour on the SAME sides, ears
  (cat A's ear ring on the viewer's right), drool, tail colours (cat B's white tail tip). Expression may change (eyelids,
  pupils, small brows, mouth); IDENTITY may not.
- Pixel art like the collection: thick black outline, flat colours, crisp square pixels, chunky pixel size like the canon PNG
  (800 px canon = 100x100 grid). Scene pixel blocks about 8 px at 1024. Crisp, no blur, no smoothing.

## CANON LOCK (mandatory)
1. KF1 run only: generate the SCENE ONLY first (no cats): `scene_bg.png` 1024x1024, living room + upright tree + star +
   gifts exactly as above. Look at `_shared\approved_examples\` first for quality and pixel size; match that finish.
2. In code paste canon_12 and canon_24 (alpha) with NEAREST at the scale and place the keyframe needs, small contact shadows.
   Save `composite_base.png`. The canon PNGs have a baked RGB fringe: remove it before pasting (mask = black outline region);
   the aura is re-added in code at the end.
3. Each keyframe is a GPT IMAGE EDIT of its composite_base (or of the approved image named in the task) with canon_12.png AND
   canon_24.png attached as references: "these exact Weird Cats characters, same fur colours and markings, same eye symbols and
   colours on the same sides, same ears, same drool; keep EXACTLY head shape, ear shape, body proportions; only change: <pose /
   expression / tree of this keyframe>". Small changes, never a redraw of the whole room. Keep the room identical to scene_bg
   except what the keyframe changes (the tree, falling baubles, star, seal).
4. Save `canon_compare.png` (canon left, your cat crops right, same scale, both cats) and check identity; reject drifted images
   into `rejected/` and redo. Write the checklist in NOTES.md (Portuguese, short).

## Palette and text
- NEVER purple / violet / lavender / magenta / pink-dominant anything (client rule; cat A's small pink eye is canon and allowed).
  Check every image; fix with an edit.
- Text ONLY: "40M+" on the seal in KF7, spelled exactly. No other letters, no gibberish, no logos, no brands, no "VIEWS", no
  "MERRY CHRISTMAS", no title.
- Ask for art WITHOUT logo/watermark/caption/title. If GPT bakes a logo or title in, remove it with an edit.

## Outputs per keyframe folder
`kf_<n>.png` (1024x1024, clean art with auras, NO title, NO logo), `kf_<n>_clean_noaura.png`, `canon_compare.png`, `NOTES.md`;
plus in kf1 also `scene_bg.png`, `composite_base.png`. Tools: ffmpeg `C:\ffmpeg\bin\ffmpeg.exe`; Python `py` (Pillow, numpy,
scipy). Code must NEVER draw, rotate, warp or cut-and-reattach a cat's body, and never rotate the tree in code (tree tilts are
GPT edits). RESUME: reuse good work already in your folder.
