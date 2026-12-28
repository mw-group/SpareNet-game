# Winter meadow cover

Every GLB embeds the same 1024 × 1024 JPEG at quality 98. The 41 UV islands have at least 10 pixels of separation. Marigold is a single opaque, unlit base-colour material.

| Model | Triangles | Limit | Connected shells | Width × depth × height (m) |
|---|---:|---:|---:|---:|
| wall-low | 696 | 700 | 1 | 2.418 × 0.509 × 0.805 |
| wall-high | 888 | 900 | 1 | 2.418 × 0.510 × 1.515 |
| wall-corner | 780 | 800 | 1 | 1.498 × 1.499 × 0.822 |
| wall-broken | 476 | 500 | 1 | 2.392 × 0.519 × 0.400 |
| snowman | 1254 | 1400 | 1 | 1.144 × 1.078 × 1.615 |
| hay | 448 | 500 | 1 | 1.303 × 1.255 × 1.210 |
| logs | 744 | 900 | 1 | 1.988 × 0.792 × 0.801 |
| crates | 692 | 700 | 3 | 1.392 × 1.107 × 0.781 |

Height starts at the snow surface. Each open base extends 0.10 m below it. The two crates and half barrel have separate shells. Counts join coincident vertices across UV seams. The sheet scales each view to fit.

Up close, the oranges show facets along their crowns, and the broken wall’s end faces have softer detail than its front. The bucket handle and scarf fringe are painted.

Rebuild from the project folder with `node blender.mjs make.py`. Add `review detail` to render the extra angle, distance and close-up checks.
