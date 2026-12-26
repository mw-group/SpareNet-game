# Traces

One unlit material `set` on one mesh `hard` per file. Each GLB contains the same opaque 1024 × 1024 JPEG at quality 92.

All 14 embedded images matched `atlas.jpg` byte for byte. The shared SHA-256 is

`6c3f8eca13f2f98ea575d55ed2c1d404811fb3e2242710cbc1501232d8c461c0`

| Model | Triangles / limit | Loose shells |
|---|---:|---:|
| sw-lowdoor | 200 / 200 | 4 |
| sw-lowdoor-far | 24 / 24 | 1 |
| sw-leaf-names | 84 / 84 | 1 |
| sw-leaf-names-far | 12 / 16 | 1 |
| sw-wardrobe-open | 188 / 190 | 3 |
| sw-wardrobe-open-far | 40 / 40 | 1 |
| sw-doormat | 44 / 44 | 1 |
| sw-path | 44 / 44 | 5 |
| sw-path-b | 44 / 44 | 5 |
| sw-feet | 36 / 36 | 2 |
| sw-slivers | 24 / 36 | 3 |
| sw-bricks | 46 / 48 | 1 |
| sw-keepsakes | 118 / 120 | 3 |
| sw-powder | 44 / 44 | 4 |

Shells count faces joined along edges after matching positions across UV and normal seams. Each path includes four detached crumbs. Only the paths and feet have open edges.

The 10 cm door thickness measures the boards. The bolt supports project forward to Y = −0.306 m. The wardrobe body keeps the reference footprint, with its doors opening beyond it.

## Review

The far wardrobe loses some of the moulding profile at an angle. The nail holes and the little keepsakes are easiest to pick out closer than 4 m. The last row of the sheet compares both levels at 45 m, assuming a 1080-pixel view and 48° vertical field of view.

Rebuild from the project folder with `node blender.mjs make.py`. The proof uses the triangles and embedded JPEG read back from the finished GLBs. Run `python3 audit.py` to repeat the file checks.

The paintings earth joinery timber wear lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
