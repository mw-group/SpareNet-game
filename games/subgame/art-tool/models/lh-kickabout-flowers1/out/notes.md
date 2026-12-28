# Flowers 1

3,792 triangles · 1024 × 1024 JPEG · 14 closed shells · 1.568309 m tall

The body is one continuous surface from the boots to the crown. Five hair locks, two scarf ends, the flower and five parts of the apron bow account for the other 13 shells. The UV islands cover 60.9% of the atlas with a minimum gap of 9.6 pixels.

The ponytail still looks angular in profile. The apron creases sharply in the deepest slide.

## File comparison

Both GLBs contain mesh `body`, material `wax` and the same 18 bones. The node hierarchy, rest transforms, inverse bind matrices and sampled animation data match exactly.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`

All ten action names and time ranges match. Durations exclude the shared 1/24 s start offset.

| Action | Reference (s) | Export (s) |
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

Checked the exported skin at 306 poses at 24 fps. No intersections were detected between triangles that do not share a vertex.
