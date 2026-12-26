# Morning Scale Street

All 26 files embed the same 1024 × 1024 JPEG, with a 12 px gutter between trims. Each file has one mesh named `hard` and one opaque material named `set`. The sheet uses the GLBs reimported into Blender. The plain man is 1.80 m tall.

| Part | Triangles | Shells | Far triangles | Far shells |
|:--|--:|--:|--:|--:|
| sw-housedoor | 110 | 2 | 17 | 2 |
| sw-housedoor-new | 108 | 2 | 17 | 2 |
| sw-window-lit | 50 | 1 | 10 | 1 |
| sw-window-head | 50 | 1 | 10 | 1 |
| sw-window-dark | 50 | 1 | 10 | 1 |
| sw-shopwindow | 74 | 1 | 14 | 1 |
| sw-airsteps | 60 | 1 | 16 | 1 |
| sw-under | 60 | 1 | 18 | 3 |
| sw-post | 16 | 1 | 8 | 1 |
| sw-rope-taut | 12 | 1 | 6 | 1 |
| sw-rope-slack | 60 | 1 | 10 | 1 |
| sw-tie | 10 | 1 | 6 | 1 |
| sw-eave | 78 | 1 | 12 | 1 |

Shells count connected geometry after welding positions across UV and normal seams. The two door shells are the entrance and the iron relief. Wall backs, beam joins and rope ends are intentionally open.

## Distance limits

The far steps are the weakest match. The closed 16-triangle form paints over the gaps between the treads, giving about 69% front silhouette overlap. I also measured less than 85% at grazing angles on the eave and looking down the rope openings. The far scale uses plaster-toned paint inside its outline. The far underside uses three open-topped beams.
