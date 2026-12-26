# The Measurer

| Asset | Triangles | Connected shells | Embedded base colour |
| --- | ---: | ---: | --- |
| sw-measurer.glb | 3,687 | 10 | 1024 × 1024 JPEG |
| sw-rope.glb | 120 | 1 | 512 × 64 JPEG |

Counts weld UV splits. The continuous figure and coat, four packets and their pocket lips use 2,735 triangles. The hank, two ties and working cord use 940. The stationary line uses 12. The tile takes a 2 m crop from the same painted strip.

Play frame zero of `talk` for the encounter. The standing bind is the hero's. All four clips use the same 32 joints. The spare back and belt sockets help the grip markers take up the loose bend during `pull`. The last ring seats on the root-only line at z = 0.60 m. The next tile starts at (0, 0.02, 0.90) facing +Z. Readback of all 67 pull keys found zero separation at the join and up to 13.31% extension between adjacent rope sections.

The fingers still move as a group. The loose cord makes a tighter turn than I would like as she sets it down. I used the previous delivery for the size check because refs/ has no same-name models. At the start of `talk`, width grew 1.2%. Height, depth and the tile dimensions stayed the same.

Rebuild with `node blender.mjs make.py`. Add `-- action audit proof reimport` to run the full review in the same Blender session.
