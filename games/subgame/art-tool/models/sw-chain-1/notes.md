# The Chain  /  VIII

All 22 files contain the same 1024 × 1024 JPEG. One unlit material `set` and one mesh `hard` per file.

| Asset | Triangles near / far | Shells near / far |
|---|---:|---:|
| sw-ironsteps | 388 / 88 | 1 / 19 |
| sw-irongallery | 120 / 44 | 1 / 1 |
| sw-felt | 60 / 12 | 1 / 1 |
| sw-strawmat | 60 / 12 | 1 / 1 |
| sw-bareboards | 84 / 18 | 1 / 1 |
| sw-flower | 180 / 36 | 1 / 1 |
| sw-pad-a | 76 / 16 | 1 / 1 |
| sw-pad-b | 76 / 16 | 1 / 1 |
| sw-pad-c | 76 / 16 | 1 / 1 |
| sw-hatch | 152 / 32 | 1 / 1 |
| sw-hatchleaf | 90 / 18 | 1 / 1 |

Shells count connected faces after welding UV and normal seams. The far stairs use nine open treads with a folded front edge, six uprights, two rails and two beams. Both row pieces have matching open ends within each level of detail.

The pads average 170–172 per channel in a surface-area sample of the embedded JPEG. The two spare iron trims are `tear` and `flake` in `paint/trims.json`.

The weakest transitions are the flower, which loses its separate leaves at distance, and the underside of the bed, where the far trestles taper. The cuff and rag corner hang down the front within the 30 cm envelope. The hatch pull is a raised ring with a recessed centre.

The sheet uses Cycles emission after GLB import. The rooms, scale figures and distant links appear only in the sheet. Run `node blender.mjs make.py` to rebuild.
