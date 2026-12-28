# Flowers 3

3,784 triangles · 1 closed shell · 1.650123 m tall · 3 influences at most per vertex.

One embedded 1024 × 1024 JPEG, quality 99. The unlit base colour uses 59 UV islands with 10 px minimum spacing and 78.8% coverage. The shortest edge measures 8.0 mm.

I split the apron below the belt so each side can swing with a leg. The fingers still look angular close up, and the fabric bunches tightly at the hips in the slide.

## Read-back comparison

Both GLBs have mesh `body` and material `wax`. All 18 bone names, rest transforms, parent links and inverse bind matrices match.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`.

Blender checked 306 whole frames after reimport. No UV seam opened and no nonadjacent triangles intersected at these frames.

All 10 action names and lengths match. Sample times and transform tracks are byte-identical. Durations below run from the first key to the last at 24 fps.

| Motion | Original (s) | Export (s) |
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
