# The Valley Post

All twelve models embed the same 1024 × 1024 JPEG at quality 97. The shared trims have 10 px of padding between patches. Every near triangle has at least 70 px/m measured from UV area divided by surface area, taking the square root.

| Asset | Triangles / limit | Connected shells |
| --- | ---: | ---: |
| hall | 2217 / 2600 | 1 |
| hall-far | 120 / 120 | 1 |
| hall-roof | 314 / 350 | 2 |
| door-hall | 398 / 450 | 1 |
| tower | 2592 / 2600 | 1 |
| tower-far | 124 / 170 | 1 |
| mill | 1524 / 1800 | 1 |
| mill-far | 140 / 150 | 1 |
| sails | 670 / 700 | 1 |
| sails-far | 60 / 60 | 1 |
| light | 2022 / 2200 | 1 |
| light-far | 160 / 160 | 1 |

The glass shares its boundary with the frame and exports as `hard-light` with `lit_shine`. Counts include the glass.

The roof gained 56 triangles. Two timber beams divide the ceiling into three recessed bays. The open border in the underside view rests on the walls. The grass and planks share the original grass patch of the atlas.

The hall faces +Y. Seat the door at (0, 5, 0) and the roof at the hall origin. The sail hub sits at (0, −3.55, 8.6) in Blender coordinates.

The emblem and shingles still soften at 60 m. Some paving and board grain repeat. The distant lamp room has four supports and the distant windows keep their daytime colour.

Rebuild with `node blender.mjs make.py`. Add `-- review` for six views per file and close-ups in `tmp/`. See `tmp/timbers.png`, `tmp/sorting-room.png` and `tmp/60m.png`.
