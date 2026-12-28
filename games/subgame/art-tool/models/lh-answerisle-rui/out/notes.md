# Rui · Island cook

5,446 triangles, 2,725 welded vertices, 1 closed shell and no loose pieces. Height matches the source at 1.771973 m with both soles at zero. The shortest edge measures 8.04 mm.

One embedded 1024 × 1024 JPEG supplies all colour and light. The 31 UV charts cover 80.0% of the atlas with 12 px minimum separation. The skin uses up to 4 weights per vertex.

## File comparison

Read `refs/rui.glb` and `out/lh-answerisle-rui.glb` after export. Both have the mesh and object `body`, material `wax` and armature `person`. All seven bone names match in order (hips, chest, head, armL, armR, legL, legR). The node hierarchy, rest transforms and inverse bind matrices match exactly.

All ten action names, channel targets, sample times and sampled values match. Length is the last key time minus the first. The original start offsets are preserved.

| Action | Reference length (s) | Export length (s) | Key range in both (s) |
| --- | ---: | ---: | ---: |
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

No intersections between non-adjacent triangles were found in the rest pose or at 536 tested animation times, including every key and the midpoints between keys. No disjoint, same-facing triangles were found within 4 mm at rest.

## Art review

The apron pocket compresses at the deepest bend in `pick`. The fingertips still look a little angular in close-up. The wheat embroidery and brass buttons are new details.

Rebuild with `node blender.mjs make.py`. The turnaround and pose renders use Blender Workbench in flat texture mode after reimporting the GLB.
