# Shot effects

Open `preview.html` offline. Select an effect and play it once, step through its frames or play the set in order. Distance mode approximates a 640 px central crop at 1920 px and 90° horizontal field of view. Only the sprite scales. The contact sheet follows the JSON order, two four-frame strips per row, with wired glass across the bottom.

Use straight alpha and normal blending, including for hot gas. All clips play once. Keep the last glass-crack frame. Anchors run from the top left and size is the full square width in metres. The sizes are suggested starting points. Align holes and glass-crack to the struck surface. Sand, water and muzzle smoke stay upright. The water ring is drawn in perspective.

Pick a single holes frame. In one-based order, concrete is 1–4, metal 5–7, wood 8–10, rock 11–12, glass 13–14 and tile 15–16. The viewer holds the first mark during group playback. Select any thumbnail to compare the others.

At 40 m the air line, smoke and fine debris can disappear, especially on sunlit concrete. The wire pitch and bounce heights are baked in. Check both against the level geometry. Fast muzzle frames can be skipped on a 60 Hz display. Slow playback exposes each one.

Rebuild with `python3 make.py` beside the `art/` directory. The four built-in image generation prompts are in `art/prompts.md`. Python, NumPy and Pillow do all the local rendering.
