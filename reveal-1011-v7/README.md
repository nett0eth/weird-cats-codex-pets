# Reveal 1011, head-turn strips v7 (refined)

Tokens #29 to #1011 (983). Canon 1/1 tokens #1 to #28 are not included: keep their v6 strips.

- `strips/<id>.png`: 1800x200 RGBA, 9 frames of 200x200 (front, up, then clockwise). The 200 px frame maps
  onto the full 800x800 token frame (multiply by 4). Frame 0 is the real token, pixel for pixel.
- Show with `image-rendering: pixelated`. In `html/<id>.html` of the v6 package only that CSS value changes
  (`image-rendering:auto` to `pixelated`); `background-size:900% 100%`, `data-hx`, `data-hy` stay the same.
- `qa.json`: per-token and per-frame measurements. `flags.json`: ids per category to look at
  (folha, item, tam, vaza, emenda, ruido, frente).
- `tools/v7.py`: the refiner. Needs the raw GPT sheets (giro2, giro4, giro5 `out/<id>.png`), the transparent
  tokens and metadata from `out-v2`, and `build.json` from the v6 package (for the background colour only).

Method: each GPT pose is fitted to the token (scale and offset on head and neck), GPT's own fringe and the
black line it draws outside the fringe are removed, the pose is voted onto the token's 100x100 cell grid over
the token's own palette, the token's real body is pinned below a minimum-difference seam at the neck, and the
aura is redrawn with the generator's rule (`engine/core.py aura_layer`).
