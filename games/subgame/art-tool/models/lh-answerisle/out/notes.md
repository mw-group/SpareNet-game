# Answer Isle · Islander

5,496 triangles, 1 connected, closed shell, 2,750 geometric vertices. Height 1.660645 m. The single `wax` material uses one embedded 1024 × 1024 sRGB JPEG. Shading, braid, embroidery and facial features are in base colour. UV islands have at least 8 px of clearance.

## Comparison of the two GLBs

I read `refs/hero.glb` and `out/lh-answerisle.glb` after export. Both contain the mesh `body` and the same seven bones (hips, chest, head, armL, armR, legL, legR). The node hierarchy, rest transforms, inverse bind matrices, all 10 motion names and all 58 animation channels match. Times, interpolation and values are unchanged. Durations run from the earliest to the last sample across each motion's channels.

| Action | Source (s) | Export (s) | Sample range (s) |
|---|---:|---:|---:|
| cheer | 1.750000 | 1.750000 | 0.041667 – 1.791667 |
| fish | 3.791667 | 3.791667 | 0.000000 – 3.791667 |
| pick | 0.583333 | 0.583333 | 0.041667 – 0.625000 |
| reel | 1.041667 | 1.041667 | 0.000000 – 1.041667 |
| sit | 4.041667 | 4.041667 | 0.000000 – 4.041667 |
| stand | 3.750000 | 3.750000 | 0.041667 – 3.791667 |
| talk | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| walk | 0.666667 | 0.666667 | 0.041667 – 0.708333 |
| wave | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| work | 1.125000 | 1.125000 | 0.000000 – 1.125000 |

## Remaining compromise

The raised sleeves intersect the hair and ears during `cheer` and `wave`. The palm also brushes the hair in `wave`. Fingers keep a fixed curl on the original arm bones.
