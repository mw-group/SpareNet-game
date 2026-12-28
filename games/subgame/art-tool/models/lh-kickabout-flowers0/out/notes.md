# Flowers · market goalkeeper

3,786 triangles · 1 closed shell · 1.7021 m tall · soles at zero.
One 1024 × 1024 JPEG in `wax` supplies all colour and shading. Chart spacing is 10 px with colour bleed. The mesh covers 81.1% of the atlas.

## File comparison

Read `refs/flowers0.glb` and `lh-kickabout-flowers0.glb` back from disk. Both have one mesh named `body` and one material named `wax`.
All 18 joint names, parents, rest transforms and inverse bind matrices match. Each vertex uses at most 3 bone weights.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`.

All 17 sampled actions match by name and duration. Both the key times and the animated values are byte-identical. Durations below run from the first key to the last at 24 fps.

| Action | Original (s) | New (s) |
|---|---:|---:|
| catch | 0.166667 | 0.166667 |
| cheer | 1.250000 | 1.250000 |
| diveL | 1.333333 | 1.333333 |
| diveR | 1.333333 | 1.333333 |
| draw | 0.250000 | 0.250000 |
| fall | 1.083333 | 1.083333 |
| hold | 2.750000 | 2.750000 |
| idle | 3.000000 | 3.000000 |
| kick | 0.500000 | 0.500000 |
| pass | 0.416667 | 0.416667 |
| ready | 2.250000 | 2.250000 |
| run | 0.666667 | 0.666667 |
| sad | 3.750000 | 3.750000 |
| slide | 0.916667 | 0.916667 |
| sprint | 0.500000 | 0.500000 |
| step | 0.583333 | 0.583333 |
| throw | 0.583333 | 0.583333 |

After reimport I checked 529 whole frames and three intermediate poses per frame interval. No intersections were detected between nonadjacent triangles.

## What I would refine

The ponytail follows the head rigidly. The original skeleton has no hair joint. The apron compresses at the inner thigh on the highest kick, and the flower petals still look angular up close.
