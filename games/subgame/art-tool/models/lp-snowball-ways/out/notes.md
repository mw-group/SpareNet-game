# Snowball Ways

All eight GLBs passed the file comparison. Each uses the same embedded 1024 × 1024 JPEG at quality 98 as its only base colour texture. Separate atlas regions have 14 px of combined padding. Repeated panels and materials reuse UVs.

## Geometry

Shells count connected surfaces per object after joining coincident positions across UV cuts. The last column also joins the matching rims of neighbouring objects. The 22 floating sparkles on powder stay separate.

| File | Triangles / limit | Shells by object | Total | Joined |
| --- | ---: | --- | ---: | ---: |
| ground0 | 2218 / 2580 | land 1, hard 5 | 6 | 1 |
| ground1 | 2226 / 2580 | land 1, hard 5 | 6 | 1 |
| ground2 | 2228 / 2580 | land 1, hard 5 | 6 | 1 |
| powder | 5472 / 5550 | powder 1, hard-light 22 | 23 | 23 |
| warm | 4488 / 4720 | embers 1, hard 59 | 60 | 1 |
| lampGo | 486 / 490 | hard 1, hard-light 4 | 5 | 1 |
| lampNo | 374 / 380 | hard 1, hard-light 4 | 5 | 1 |
| post | 568 / 570 | soft 2, hard 1, hard-light 2 | 5 | 1 |

## Reference comparison

Object / mesh / material names below match the reference exactly. Every node has identity transforms and origin (0, 0, 0) in both files. Boxes give file minima and maxima in glTF XYZ metres, rounded to 1 mm. The percentage is the largest size change on any axis before rounding.

| File | Object / mesh / material | Reference box | Exported box | Max change |
| --- | --- | --- | --- | ---: |
| ground0 | `land / land / solid`<br>`hard / hard / solid` | (-31.000, 0.000, -12.000) – (31.000, 1.520, 12.000) | (-31.000, 0.000, -12.000) – (31.000, 1.520, 12.000) | 0.0002% |
| ground1 | `land / land / solid`<br>`hard / hard / solid` | (-31.000, 0.000, -12.000) – (31.000, 1.532, 12.000) | (-31.000, 0.000, -12.000) – (31.000, 1.532, 12.000) | 0.0006% |
| ground2 | `land / land / solid`<br>`hard / hard / solid` | (-31.000, 0.000, -12.000) – (31.000, 1.405, 12.000) | (-31.000, 0.000, -12.000) – (31.000, 1.405, 12.000) | 0.0000% |
| powder | `powder / powder / solid`<br>`hard-light / hard / lit_shine` | (-2.850, -0.060, -12.500) – (2.850, 0.860, 12.500) | (-2.850, -0.060, -12.500) – (2.850, 0.860, 12.500) | 0.0008% |
| warm | `embers / embers / embers_shine`<br>`hard / hard / solid` | (-2.750, -0.020, -12.691) – (2.750, 0.243, 12.500) | (-2.750, -0.020, -12.691) – (2.750, 0.243, 12.500) | 0.0000% |
| lampGo | `hard / hard / all_shine.001`<br>`hard-light / hard.001 / all_shine` | (-0.460, -0.420, -0.460) – (0.460, 0.620, 0.460) | (-0.460, -0.420, -0.460) – (0.460, 0.620, 0.460) | 0.0000% |
| lampNo | `hard / hard / all_shine.001`<br>`hard-light / hard.001 / all_shine` | (-0.460, -0.420, -0.460) – (0.460, 0.620, 0.460) | (-0.460, -0.420, -0.460) – (0.460, 0.620, 0.460) | 0.0000% |
| post | `soft / soft / wax`<br>`hard / hard / solid`<br>`hard-light / hard.001 / lit_shine` | (-0.710, -0.201, -0.412) – (0.710, 2.582, 0.406) | (-0.710, -0.201, -0.412) – (0.710, 2.582, 0.406) | 0.0003% |

The six ground ends have identical edge positions. The track surfaces are open at their outlines. The post and signals close across their material boundaries. The check found no intersections or gaps below 5 mm between nonincident triangles.

## Art notes

The green glass carries a split lightning bolt on all four faces. The red glass carries a stop bar. The cluster on ground2 is spread slightly to keep the snow caps clear of one another. Internal part bounds change where the glass, posts and stones now meet their neighbours without overlap.

The snow caps still show a few straight edges up close, especially at the ends of the crossbeam. The three stone paintings repeat along warm.

Rebuild with `node blender.mjs make.py`. The unlit sheet uses the exported GLBs. The individual studies and two course views are in `tmp/`.

Shared JPEG SHA-256 `c7db9b9987fe24f236b89e1b8e133c17d0e16184ec8a9eb835946939cf496222`
