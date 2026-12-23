# Green Valley

All 13 files share one 1024 × 1024 RGB JPEG and one unlit material, `set`. The sheet shows two views of each model, scaled to fit.

| Model | Triangles | Shells | Far triangles | Far shells |
|---|---:|---:|---:|---:|
| oak | 340 | 1 | 50 | 1 |
| pine | 219 | 1 | 48 | 6 |
| birch | 270 | 1 | 40 | 1 |
| old | 2,200 | 4 | 220 | 1 |
| snag | 420 | 5 | 48 | 1 |
| briar | 1,560 | 5 | 260 | 1 |
| bush | 130 | 1 | — | — |

The old tree's counter, shelf and badge are separate. Each bramble stem includes its own flowers and thorns. The near meshes open below grade. The far meshes are closed except for the pine.

## Revision

The bush has three joined lobes and nine broad tips. The far pine has five six-point skirts (30 triangles), a lid under the lowest skirt (4), a four-sided trunk (8) and six drooping tips (6). The sheet predates this pine revision.

Against `out/pine.glb`, mean silhouette overlap was **81.76% for `refs/pine-far-example.glb`** and **93.62% for `out/pine-far.glb`**. The new pine scored higher in all eight views. I measured intersection over union at 60 m every 45° from the front, with the same framing, 1.55 m eye height, 55° vertical field of view and 960 px frame height. Both near and far averaged 99.85 out of 255 in unlit sRGB luma.

## What still shows

A few bush tips still look angular in profile. The lowest pine skirt loses some of the near tree's ragged edge, especially from the front. The accepted briar remains at 1,560 triangles, above the original 1,500 limit, and uses less texture detail on its highest roses.
