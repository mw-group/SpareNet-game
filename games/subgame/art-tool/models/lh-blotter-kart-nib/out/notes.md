# Nib

3,474 triangles · 2 closed shells (penguin and kart) · 1.278809 m high, matching the original. One embedded 1024 × 1024 RGB JPEG, quality 98. The UV islands cover 61.5% with a measured minimum gap of 8.7 px.

## Comparison of both GLBs

Both files have mesh `body` on the `driver` rig. Both use `solid`. The original `wax` material stays unused. The five joint names match in order, as do their rest transforms, hierarchy and inverse bind matrices.

`cart`, `body`, `head`, `armL`, `armR`

All five clips match, including every time sample, value and interpolation mode. Times are in seconds. Four actions have a one-frame lead-in. After reimport I checked 170 frames at 24 fps and found no intersections between triangles without shared vertices.

| Action | Source range | Duration | Export range | Duration |
| --- | --- | ---: | --- | ---: |
| air | 0.000000 – 0.375000 | 0.375000 | 0.000000 – 0.375000 | 0.375000 |
| cheer | 0.041667 – 1.125000 | 1.083333 | 0.041667 – 1.125000 | 1.083333 |
| hit | 0.041667 – 1.458333 | 1.416667 | 0.041667 – 1.458333 | 1.416667 |
| idle | 0.041667 – 2.791667 | 2.750000 | 0.041667 – 2.791667 | 2.750000 |
| lean | 0.041667 – 1.291667 | 1.250000 | 0.041667 – 1.291667 | 1.250000 |

## Art check

At full lean the flippers lift slightly off the steering rim. The feather tips still look angular close up. I kept the original motions and used painted divisions on the flippers.
