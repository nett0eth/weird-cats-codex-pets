# Weird Cursor, GPT sprite pilot (3 launch cats)

Goal: refined pixel-art animation sheets for the Weird Cursor (a Weird Cat that walks around as the mouse pointer), drawn in GPT image (Astra 6.3 via Codex CLI), for Beanie, Rusty and Glitch.

Inputs in `guides/`:
- `<cat>-canon.png`: the canonical Codex Pet art. Identity lock: same colours, eyes, mouth, hat, collar, tail. No new items, no clothes.
- `<cat>-<anim>-pose-guide.png`: 1024x512 sheet, 4 columns x 2 rows of 256x256 cells, frames 1-8 left to right, top row first. These are rough poses from our skeleton rig: copy the pose, timing and facing of each cell, not its drawing quality.

Output per guide: one PNG, same layout (1024x512, 4x2 cells of 256x256, frame order unchanged), pure white background (#FFFFFF) outside the cat, one cat per cell, same size and same ground line in every cell, facing the same way as the guide (three-quarter view toward the lower left).

Style: crisp Weird Cats pixel art like the canon Codex Pet (big chibi head, small body, short legs, thin tail), thick black outline, the red/blue/green glitch fringe of the collection, flat colours, no gradients, no blur, no shadows on the ground, no text, no grid lines.

Prompt template:
"Pixel art animation sprite sheet of <CAT DESCRIPTION>, exactly the cat in image 1 (canon). 8 frames on a 4x2 grid of equal square cells, frame order left to right, top row first, matching the poses in image 2 frame by frame: <ANIMATION>. Same cat size and same ground line in every cell, three-quarter view facing lower left. Crisp pixel art, thick black outline, thin red, blue and green glitch fringe around the outline like image 1, flat colours. Pure white background, no grid lines, no text, no shadow."

Cats:
- beanie: black cat, red ribbed beanie, pink sleepy left eye, yellow sleepy right eye, white zigzag teeth.
- rusty: orange cat with darker stripes, red beanie, X eye and yellow spiral eye, stitched mouth, blue collar with yellow tag (check canon).
- glitch: white cat, black X eye, cyan spiral eye, stitched black mouth, spiked black collar (check canon).

Animations: idle (breathing, tail sway), walk (4-leg walk cycle), sit (sitting, blinks, tail on the ground), leftPaw (rears back and slaps forward), hatPull (Beanie pulls the beanie down over its eyes and back up), cupKnock (Rusty reaches and knocks a small white mug off, it tips and spills), glitchTp (Glitch flickers, breaks into glitch slices, vanishes, reappears).

Output folder: `out/<cat>-<anim>.png`. 1 take each, a 2nd take only if the cat breaks canon.
