# Club 2 · Honey

5,560 triangles, 1 connected shell, 2,782 welded vertices. Height 1.442132 m. Soles at zero, facing Blender −Y.

One embedded 1024 × 1024 JPEG at quality 98. The UVs cover 80.7% of the atlas with 10 px between separate charts. Material `wax` has one base colour texture. No vertex colours. Up to 3 weights per corner.

## Comparison of the two GLBs

Read `refs/club2.glb` and `out/lh-rumble-club2.glb` after writing. Mesh and object names match (`soft`). The armature is `club2`. All 16 bone names, the hierarchy, rest transforms and inverse bind matrices match. The sampled channels, times and values are byte-identical.

`hips`, `chest`, `head`, `earL`, `earR`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `tail`, `legL`, `shinL`, `legR`, `shinR`

Durations run from the first key to the last. Both files start at 0.041667 s. The end time is also listed for players that count from zero.

| Action | Reference (s) | Export (s) | End in both (s) |
|---|---:|---:|---:|
| cheer | 1.000000 | 1.000000 | 1.041667 |
| clap | 1.250000 | 1.250000 | 1.291667 |
| glad | 1.666667 | 1.666667 | 1.708333 |
| idle | 3.250000 | 3.250000 | 3.291667 |
| ready | 3.000000 | 3.000000 | 3.041667 |
| sad | 2.583333 | 2.583333 | 2.625000 |
| throw | 2.250000 | 2.250000 | 2.291667 |

## Limitations

The paws clip the cheek fur and flower in cheer and brush one ear in glad. There is some clipping where the arm presses into the belly in ready and at deep bends in throw. The painted smile stays fixed in sad.

Rebuild with `node blender.mjs make.py` from the project folder. The Blender script uses the saved turnaround in `concept.png` as its paint source.
