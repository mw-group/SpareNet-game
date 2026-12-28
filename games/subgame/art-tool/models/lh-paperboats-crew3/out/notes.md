# Paperboats · Crew 3

2,200 triangles, 1 connected shell, 1,024 × 1,024 JPEG base color. The body, feelers, fingers and oars share a closed surface. The grips meet the wood at welded loops. The 10 UV islands use 80.8% of the atlas with at least 14 pixels between islands.

The original paddle tips reach 71.8 mm below the origin. Both files span 0.9140625 m vertically, with the same pivot and hand positions.

## File comparison

I read both GLBs and verified identical node transforms, inverse bind matrices, animation targets, sample times and values.

- Both files have one mesh named `soft` and one material named `wax`. The new mesh uses at most 2 bone weights per vertex.
- The eight bones match in name and order. `low`, `body`, `head`, `wingL`, `wingR`, `shell`, `oarL`, `oarR`.

| Action | crew3.glb (s) | New GLB (s) |
| --- | ---: | ---: |
| cheer | 1.000000 | 1.000000 |
| cold | 2.041667 | 2.041667 |
| glanceL | 1.166667 | 1.166667 |
| glanceR | 1.166667 | 1.166667 |
| hit | 1.041667 | 1.041667 |
| left | 1.041667 | 1.041667 |
| right | 1.041667 | 1.041667 |
| row | 1.166667 | 1.166667 |
| wait | 3.750000 | 3.750000 |

Lengths run from the earliest to the latest key across all channels of each clip.

## Remaining compromise

From behind, the fingers still read as mittens. The red tips show some facets in close-up.
