# Dropfields II

Each of the 24 GLBs contains the same 487,018-byte 1024 × 1024 JPEG. I extracted each image buffer and compared its bytes and SHA-256 with `refs/drop.jpg`. All 24 matched.

`3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b`

| Stem | Triangles | Far triangles | Shells | Far shells |
|---|---:|---:|---:|---:|
| sw-gable | 260 | 24 | 1 | 1 |
| sw-mattress | 138 | 20 | 1 | 1 |
| sw-table | 150 | 20 | 8 | 1 |
| sw-mat | 20 | 2 | 1 | 1 |
| sw-mirror | 70 | 24 | 1 | 1 |
| sw-deck | 56 | 4 | 2 | 2 |
| sw-rope | 54 | 18 | 1 | 1 |
| sw-knot | 319 | 39 | 1 | 1 |
| sw-plot | 130 | 30 | 2 | 1 |
| sw-crate-open | 100 | 24 | 2 | 1 |
| sw-marks | 70 | 16 | 1 | 1 |
| sw-line | 40 | 12 | 1 | 1 |

Shells count connected pieces after welding identical positions. The deck has separate top and bottom skins. The rope, knot, line and deck rims match exactly at their joins.

The unlit gable averages 175 front and 179 back. Its far version averages 171 and 170. These are mean RGB values over covered pixels on a 0–255 scale.

## Remaining compromises

- At 45 m the gable tapers at the edges and the window becomes a solid shutter panel. The table keeps two supports and the plot becomes mostly string. The mattress seams merge and the mirror arch squares off.
- The 85% silhouette target fails in some views of the table, plot, mirror, growth marks, knot and measuring line. The mat and deck lose edge-on coverage. The far mat has no thickness.
- I treated the table height as including its crockery. Its surface is 0.70 m high and the jug reaches 0.839 m. The crate lid leans out to x = 1.789 m. A tonal seam remains where rope lengths meet.
- Reused atlas crops share UV space. The existing artwork does not leave an independent eight-pixel gutter around every crop.

## Rebuild

Run `node blender.mjs make.py`, then `python3 finish.py` from the project folder. The latter reads only the exported geometry and embedded artwork for the sheet. It also writes per-file measurements to `tmp/checked.json`. Use `node blender.mjs make.py verify` for an independent Blender import and Workbench proof.

sw-gable-far, sw-knot-far and sw-mirror-far are copies of the near files: with 24 to 39 triangles they did not look like the same thing.
