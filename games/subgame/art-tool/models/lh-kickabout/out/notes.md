# Market bakery • after-hours football

3,796 triangles · 1.674216 m tall · 1024 × 1024 embedded JPEG · 78.2% UV coverage · 8 px minimum chart gutter.

2 closed shells after welding UV seams. The continuous player includes the boots, fingers, scarf, hair and cap (3,640 triangles). The vented apron has its own lining and hem (156 triangles). Each side follows its thigh. The shortest edge is 8.06 mm.

## Reference check

Read both `refs/bakery1.glb` and `out/lh-kickabout.glb`. Both contain the single mesh and mesh node `body` and material `wax`. The joint order, hierarchy, rest transforms and inverse bind matrices match. The maximum number of nonzero weights per corner is 3.

All 18 bone names match in order. `root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`.

All ten action names and durations match. Time is measured between the first and last samples. The original channel targets, interpolation and binary samples are unchanged.

| Action | Reference (s) | Export (s) |
|---|---:|---:|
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

Checked 602 poses at 48 Hz from the exported GLB. No intersections were detected between triangles without shared vertices at those times.

## Limitations

The sleeves pinch a little at the shoulders in the cheer. The apron bends more stiffly than loose canvas.

Rebuild with `node blender.mjs make.py` from the workspace root. The bake uses the saved turnaround `concept.png`. The unlit sheet uses the reimported GLB.
