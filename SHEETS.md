# Using PNG sprite sheets instead of the rig

Put one PNG per cat in `src/art/` and describe them in `src/art/pack.json`:

```json
{
  "engine": "sheet",
  "frameW": 64, "frameH": 64,
  "anchor": [32, 58],
  "cats": [
    { "id": "beanie", "name": "Beanie", "sheet": "beanie.png" },
    { "id": "rusty",  "name": "Rusty",  "sheet": "rusty.png" },
    { "id": "glitch", "name": "Glitch", "sheet": "glitch.png" }
  ],
  "clips": {
    "idle":     { "row": 0,  "frames": 4, "fps": 6,  "loop": true },
    "walk":     { "row": 1,  "frames": 8, "fps": 10, "loop": true },
    "run":      { "row": 2,  "frames": 6, "fps": 14, "loop": true },
    "sit":      { "row": 3,  "frames": 4, "fps": 4,  "loop": true },
    "lieDown":  { "row": 4,  "frames": 4, "fps": 8 },
    "sleep":    { "row": 5,  "frames": 4, "fps": 3,  "loop": true },
    "wakeUp":   { "row": 6,  "frames": 4, "fps": 8 },
    "leftPaw":  { "row": 7,  "frames": 4, "fps": 12 },
    "rightPaw": { "row": 8,  "frames": 4, "fps": 12 },
    "bothPaws": { "row": 9,  "frames": 4, "fps": 12 },
    "spinFall": { "row": 10, "frames": 8, "fps": 10 },
    "purrTurn": { "row": 11, "frames": 6, "fps": 8 },
    "meow":     { "row": 12, "frames": 6, "fps": 8 },
    "roll":     { "row": 13, "frames": 6, "fps": 10 }
  }
}
```

- Every sheet uses the same grid: frames go left to right, clips go top to bottom.
- `anchor` is where the cat's feet are inside one frame. The cat's feet sit just below the mouse pointer.
- `dirs`: leave it out (or `2`) when the art faces right; the app mirrors it for left. Use `8` when a clip has 8 rows, one per direction, in this order: down, down-right, right, up-right, up, up-left, left, down-left.
- `baseScale` (optional) shrinks big art to cursor size; the Medium size is 1.5 × baseScale.
- An optional `signature` clip is each cat's own trick, played once after the cat has been idle for a while.
- Only `idle` and `walk` are required. `rightPaw` falls back to `leftPaw`. A missing clip is skipped (no paw, no roll, and so on).
- Keep the pixel art crisp: the app scales it with nearest-neighbour, never smooths it.
