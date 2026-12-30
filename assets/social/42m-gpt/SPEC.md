# Weird Cats: 42M+ GIPHY milestone GIF "LIQUID" - keyframes (spec)

A pixel-art take on the classic viral "cats are liquid" videos: a cat sees a glass jar that is clearly far too small,
and pours itself inside like liquid until it fills the jar perfectly. The second cat tries the same with a tiny glass and
fails (its body spills over the rim like a muffin top). The jar ends up glowing gold with "42M+" on it. Same quality
standard and CANON LOCK method as the approved 36M v2 / 37M / 39M / 40M milestone GIFs (see `_shared\approved_examples\`;
39m_kf1, 39m_kf8 and 40m_kf1 = latest approved finish and pixel size). Phase 1 = keyframes only, NO animation.
You make the work named in your task. Work ONLY inside your own subfolder of D:\Downloads\WeirdCats_42M. Never write anywhere
else. Image generation/editing: GPT image model (full GPT scene). DISK SPACE IS VERY TIGHT (D: about 500 MB free): keep at
most 2 rejected images, save PNGs optimized (Pillow optimize=True), never save intermediate copies you do not need.

## Camera and scene (ONE fixed camera for ALL keyframes, straight-on view of a kitchen-table corner at night)
- Static camera, perfectly straight-on and level. A cosy small room at night. The cats and the glass stand on a big WOODEN
  TABLE TOP / low wide wooden bench that fills the bottom of the frame: front edge of the table at y ~980, table surface
  from y ~760 to y ~980 (warm chestnut wood, a few plank lines). Back wall above it.
- Back wall: deep ink navy to muted marine blue, simple. A warm little wall lamp or a hanging bulb on the RIGHT (x ~820-950,
  y ~380-520) is the warm key light; a dark window with a crescent moon and a couple of stars on the RIGHT half (x ~600-860,
  y ~360-640) is allowed. A small potted plant or two stacked books at the far right edge of the table (x ~900-1024) allowed.
- THE JAR: one big clear GLASS JAR / round fishbowl-style glass vase standing on the table at the CENTRE, x ~420-610, bottom at
  y ~930, round belly about 190 px wide, height about 260 px (top at ~y 670), with a NARROW NECK / opening only about 80 px wide
  at the top. Thick dark outline, pale cyan-white glass highlights (stepped pixel glints), the table and wall visible through
  it with a slight blue tint. It must read instantly as "way too small for a cat".
- THE SMALL GLASS (from KF4): a short tumbler / drinking glass about 90 px wide, 110 px tall, on the RIGHT of the jar
  (x ~690-780, bottom y ~930).
- Weird Cats night mood, NO purple: navy wall, charcoal shadows (#0c0d0f), warm wood, warm lamp glow, cool moonlight.
- TOP-LEFT CORNER (x 0-300, y 0-220) always plain dark wall: code adds the site logo there. The top 32% (y 0-330) must be calm
  dark wall with no props in EVERY keyframe: code adds the title "42M+" + "VIEWS ON GIPHY" there in the final keyframe.
- No text anywhere except "42M+" on the jar label in the final keyframe.

## The cats (two canonical cats, sitting-cat chibi silhouettes, about 220-250 px tall when sitting)
- CAT A, the liquid cat = canon_21 (`_shared\canon_21.png`): CREAM / pale peach cat, a BROWN patch over the ear and side of the
  head on the viewer's RIGHT, brown tail, dark STITCH lines (scar stitches) across the face and across the chest, CYAN
  half-lidded eye on the viewer's LEFT, black "X" stitched eye on the viewer's RIGHT, small "w" cat mouth.
- CAT B, the one who fails = canon_27 (`_shared\canon_27.png`): GREY TABBY cat with darker stripes, PINK concentric-ring eye on
  the viewer's LEFT, LIME-GREEN concentric-ring eye on the viewer's RIGHT, pink tongue sticking out, and its canon dizzy
  props floating beside its head on the viewer's right (three small black dots + a small yellow round "X" coin). Grey tail.
- AURA (both cats): the aura baked in their canon PNGs (RGB Classic: left #FC0000, right #0004F4, top #0CB404, bottom #0CB404),
  1-art-pixel fringe around each cat silhouette. Apply it in code around each cat's OWN outline (mask = region enclosed by the
  cat's thick black outline). Never fill holes / closing / convex hull. Where cat A is INSIDE the glass, the aura follows the
  cat's outline seen through the glass (it may be a bit fainter); never put the aura around the jar itself.
- Body: chibi cats from the collection: huge round head (55-60% of height), pointed ears, compact body, stubby round paws (never
  human fingers), curled tail. ANATOMY: exactly one tail and exactly four legs per cat. NO clothes, NO hats, NO scarves, NO
  cigars/smoke, NEVER purple drips. Cats never talk: no speech bubbles, no text near the cats.
- Faces always readable: both eyes visible and on the correct sides; never a cat seen only from behind.

## Keyframes (5, 1024x1024, same room, camera and light)
1. KF1 "TOO SMALL": the empty jar stands in the centre. Cat A sits on the table to the LEFT of the jar (x ~140-360), leaning
   toward it, staring at the opening with intense focus, ears forward, tail up. Cat B sits on the RIGHT (x ~680-900), skeptical,
   head tilted, unimpressed (keep its ring eyes; expression via head tilt and tongue), facing the camera.
2. KF2 "POURING": cat A is pouring itself INTO the jar head-first through the narrow neck like thick liquid: its head and
   front body are already inside, squished into the round bottom of the jar, face pressed against the glass and LOOKING AT THE
   CAMERA through the glass (both eyes visible, correct sides); its hind legs and tail still stick up out of the neck above
   the rim, the middle of the body stretched thin like poured honey through the neck. Cat B watches with eyes wide and tongue
   out, leaning back.
3. KF3 "PERFECT FIT": cat A is COMPLETELY inside the jar, its body molded to the jar's round shape like liquid filling a glass
   (a round cream ball of cat with the brown tail curled around inside the glass), ears folded a little by the curved glass,
   face pressed to the front of the glass, smug half-lidded satisfied look, cheeks squished on the glass. Not one hair outside.
   Cat B: jaw dropped, both front paws on its cheeks.
4. KF4 "YOUR TURN": cat A still perfectly inside the jar, smug. Cat B now SITS IN the small tumbler glass on the right
   (x ~690-780): only its bottom fits, its chubby body bulges and spills over the rim all around like a muffin top, legs and
   tail dangling over the sides, glass looks overfilled; annoyed grumpy face, tongue out. 
5. KF5 "42M+ FINAL": same room. Cat A still inside the jar, now facing the camera proudly. The JAR glows warm GOLD from inside
   (gold radial shine, gold/white sparkles, a few confetti bits in gold, red, teal, white; NO purple/pink), and a round
   gold label / plaque is fixed on the front of the jar's belly reading "42M+" in chunky gold pixel digits on a dark plate
   (about 150 px wide, at y ~820, readable, not covering cat A's face). Cat B still stuck in its tumbler, giving up, but happy.
   Top 32% calm dark wall (the glow may reach up to y ~360). Code adds "42M+ / VIEWS ON GIPHY" and the logo on top later.
   The loop then cuts back to KF1.

## Character rules (mandatory)
- Keep identity: fur colours and pattern on the SAME sides as canon, which eye is which symbol/colour on the SAME sides,
  stitches, cat A's brown ear patch on the viewer's right, cat B's dizzy props on the viewer's right, tail colours.
  Expression and body squish may change (that is the joke: cat A is liquid); IDENTITY may not.
- Pixel art like the collection: thick black outline, flat colours, crisp square pixels, chunky pixel size like the canon PNG
  (800 px canon = 100x100 grid). Scene pixel blocks about 8 px at 1024. Crisp, no blur, no smoothing.

## CANON LOCK (mandatory)
1. KF1 run only: generate the SCENE ONLY first (no cats): `scene_bg.png` 1024x1024, room + table + empty jar exactly as above.
   Look at `_shared\approved_examples\` first for quality and pixel size; match that finish.
2. In code paste canon_21 and canon_27 (alpha) with NEAREST at the scale and place the keyframe needs, small contact shadows.
   Save `composite_base.png`. The canon PNGs have a baked RGB fringe: remove it before pasting (mask = black outline region);
   the aura is re-added in code at the end.
3. Each keyframe is a GPT IMAGE EDIT of its composite_base (or of the approved image named in the task) with canon_21.png AND
   canon_27.png attached as references: "these exact Weird Cats characters, same fur colours and markings, same eye symbols and
   colours on the same sides, same ears, same stitches; keep EXACTLY head shape, ear shape, face; only change: <pose /
   squish / glass of this keyframe>". Keep the room identical to scene_bg except what the keyframe changes.
4. Save `canon_compare.png` (canon left, your cat crops right, same scale, both cats) and check identity; reject drifted images
   into `rejected/` and redo. Write the checklist in NOTES.md (Portuguese, short).

## Palette and text
- NEVER purple / violet / lavender / magenta anything (client rule; cat B's pink eye ring and pink tongue are canon and
  allowed). Check every image; fix with an edit.
- Text ONLY: "42M+" on the jar label in KF5, spelled exactly. No other letters, no gibberish, no logos, no brands.
- Ask for art WITHOUT logo/watermark/caption/title. If GPT bakes one in, remove it with an edit.

## Outputs per keyframe folder (kf1 ... kf5)
`kf_<n>.png` (1024x1024, clean art with auras, NO title, NO logo), `kf_<n>_clean_noaura.png`, `canon_compare.png`, `NOTES.md`;
plus in kf1 also `scene_bg.png`, `composite_base.png`. Python `py` (Pillow, numpy, scipy). Code must NEVER draw, rotate,
warp or cut-and-reattach a cat's body (all squish / pour poses are GPT edits). RESUME: reuse good work already in your folder.
When all five are done, also save `D:\Downloads\WeirdCats_42M\keyframes\kf_1.png ... kf_5.png` copies and a contact sheet
`keyframes\contact.png` (5 thumbnails in a row, 400 px each).
