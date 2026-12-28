# Bibi

5,480 triangles · 1 connected shell · 1.62890625 m tall · one 1024 × 1024 base colour JPEG, quality 99. The UV islands cover 84.4% of the image with a minimum gap of 9.8 pixels. The mesh uses up to 4 weights per vertex.

## File comparison

Read back `refs/bibi.glb` and `out/lh-answerisle-bibi.glb`. All names, rest transforms, inverse bind matrices, channel targets, sample times and values match exactly.

| Item | Reference | Delivery |
| --- | --- | --- |
| Bones | `hips`, `chest`, `head`, `armL`, `armR`, `legL`, `legR` | `hips`, `chest`, `head`, `armL`, `armR`, `legL`, `legR` |
| Meshes | `body` | `body` |
| Materials | `wax` | `wax` |

Lengths use the first and last keyed times in each clip. The last column also gives the original time range for players that measure from zero.

| Action | Reference (s) | Delivery (s) | First to last key (s) |
| --- | ---: | ---: | ---: |
| `cheer` | 1.750000 | 1.750000 | 0.041667 – 1.791667 |
| `fish` | 3.791667 | 3.791667 | 0.000000 – 3.791667 |
| `pick` | 0.583333 | 0.583333 | 0.041667 – 0.625000 |
| `reel` | 1.041667 | 1.041667 | 0.000000 – 1.041667 |
| `sit` | 4.041667 | 4.041667 | 0.000000 – 4.041667 |
| `stand` | 3.750000 | 3.750000 | 0.041667 – 3.791667 |
| `talk` | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| `walk` | 0.666667 | 0.666667 | 0.041667 – 0.708333 |
| `wave` | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| `work` | 1.125000 | 1.125000 | 0.000000 – 1.125000 |

The mesh passed a 4 mm rest clearance test. I checked 532 frames at 24 fps in Blender. No non-adjacent triangles intersected at those frames.

## Art note

The seven-bone rig leaves each arm straight through the elbow. The upper sleeves still narrow a little at the top of a wave. I would like more independent movement in the ends of the hair.
