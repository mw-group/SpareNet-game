# Level 2 · High noon

Run `python3 build.py` from this folder, then `python3 verify.py`. Run `python3 review.py` to refresh the contact sheets in `review/`. The rebuild uses Pillow, NumPy, the supplied references and four saved design sheets. It works offline.

The built-in image tool supplied the large architectural and siege designs in `design/`. Prompts are in `design/prompts.json`. The renderer selects coverage and palette colours per cell, inks silhouettes and applies pixel repairs. Scenery, tiles, props, damage and motion use indexed drawing code. The previews use the supplied cast and run poses. The enemy sheet has a measured 6× grid and also supplied the small tank base. Rosa stands 57 pixels high.

## Placement

- `map.json` uses top-left pixel coordinates. Actor and encounter positions use the left edge and foot height. Sheet indices start at zero and run across rows. Loop back after the last frame. Use the listed frame as the starting phase.
- The 7,040 × 360 overview shows both paths, with the house fronts in successive damage states. For the chase, start all three whole. Swap each at its existing origin. The fountain tank is the midboss and becomes available after the fight.
- The sun appears once. Camera shots apply each layer’s scroll factor. The overview lays the layers out at camera zero. Draw water and drains above the floor, then actors and foreground.
- In `vehicles/tank.png`, draw hull 7 and a turret from 8–12 at the same origin. Frames 1–6 include the turret. Frame 13 is damaged. Break sheets use a bottom-centre pivot, with whole at 0, impact at 1–6 and debris at 7.

Checked the palette, alpha, native grid, seams, frame sizes, actor footing, ladder clearance, ground continuity and map replay. Combat timing and jump distances still need an engine playtest.
