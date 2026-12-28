# Orizu

3,492 triangles · 2 closed shells (driver and kart) · one 1024 × 1024 RGB JPEG in Base Color. UVs use 76.2% of the atlas with at least 10 pixels between islands. Up to 2 bone weights per vertex.

## GLB comparison

Read `refs/kart-orizu.glb` and `out/lh-blotter-kart-orizu.glb` after export. Both use mesh `body` and material `solid`. The source also lists an unused `wax` material. Bone names match in order (cart, body, head, armL, armR). Hierarchy, rest transforms, inverse bind matrices and all animation channels, times, values and interpolation match exactly.

Both span 0.229980 to 1.560059 m vertically in the rest pose, for a total height of 1.330078 m. The origin leaves clearance for the separate wheels.

Times are in seconds. Span runs from first to last key. End is the clip length measured from zero in both files.

| Motion in both | First key | Source span | Export span | End |
| --- | ---: | ---: | ---: | ---: |
| air | 0.000000 | 0.375000 | 0.375000 | 0.375000 |
| cheer | 0.041667 | 1.083333 | 1.083333 | 1.125000 |
| hit | 0.041667 | 1.416667 | 1.416667 | 1.458333 |
| idle | 0.041667 | 2.750000 | 2.750000 | 2.791667 |
| lean | 0.041667 | 1.250000 | 1.250000 | 1.291667 |

## Remaining issue

The gloves cross the steering wheel during `lean` and briefly in `hit`. I kept the source shoulder motion and fixed steering position. The fingers rely on painted separations at close range.
