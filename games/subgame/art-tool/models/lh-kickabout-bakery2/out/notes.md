# Market bakery · 02

3,784 triangles, 1 connected shell, 1,894 vertices before UV splits. One embedded 1024 × 1024 JPEG in the base color of `wax`. UV coverage is 65.8%, with 9.3 px minimum space between islands. Up to 3 bone weights per vertex.

## File comparison

Read both GLBs. The mesh name `body`, material name `wax`, all 18 bones, hierarchy, rest transforms, inverse bind matrices and all ten sampled clips match. Height is 1.580351 m in both files. The new soles start at zero.

Bones in skin order are ‘root’, ‘hips’, ‘spine’, ‘chest’, ‘neck’, ‘head’, ‘armL’, ‘foreL’, ‘handL’, ‘armR’, ‘foreR’, ‘handR’, ‘legL’, ‘shinL’, ‘footL’, ‘legR’, ‘shinR’, ‘footR’.

| Motion | Reference (s) | Delivery (s) |
| --- | ---: | ---: |
| cheer | 1.250000 | 1.250000 |
| draw | 0.250000 | 0.250000 |
| fall | 1.083333 | 1.083333 |
| idle | 3.000000 | 3.000000 |
| kick | 0.500000 | 0.500000 |
| pass | 0.416667 | 0.416667 |
| run | 0.666667 | 0.666667 |
| sad | 3.750000 | 3.750000 |
| slide | 0.916667 | 0.916667 |
| sprint | 0.500000 | 0.500000 |

The times are last sample minus first sample. The first sample remains at 1/24 s. The build exports the Blender actions, then restores the exact source samples to avoid resampling drift.

## What I would refine

The split apron bends with the thighs. It creases sharply on the deepest kick and slide. The sleeves twist at the top of the cheer. Some cloth folds intersect at the armpits and inner thighs in tightly bent poses.
