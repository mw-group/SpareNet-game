# Alley equipment

The build compared each exported GLB with its namesake in `refs/`. All mesh node, mesh data and material names match, including the exact suffix on the ball grips. All origins and axes match. Each node has an identity transform.

| File | Object → material, matched | Triangles / limit | Shells by object | Joined shells |
| --- | --- | ---: | ---: | ---: |
| ball0 | `ball` → `all_shine`<br>`hard` → `all_shine.001` | 1516 / 1540 | 1 + 3 | 1 |
| ball1 | `ball` → `all_shine`<br>`hard` → `all_shine.001` | 1516 / 1540 | 1 + 3 | 1 |
| ball2 | `ball` → `all_shine`<br>`hard` → `all_shine.001` | 1516 / 1540 | 1 + 3 | 1 |
| ball3 | `ball` → `all_shine`<br>`hard` → `all_shine.001` | 1516 / 1540 | 1 + 3 | 1 |
| pin | `hard` → `all_shine` | 720 / 750 | 1 | 1 |
| bar | `hard` → `solid` | 264 / 280 | 1 | 1 |

Shell counts join equal positions across UV and normal splits. Each ball has one outer skin and three recessed grip cups on `hard`. They meet edge to edge at the rims. The assembled surface of each file is closed, with no loose pieces or self-intersections detected.

## Bounds

The boxes below give minimum and maximum coordinates in millimetres, in glTF X, Y, Z order with Y up. Error is the largest change in overall length on any axis. Origin is the same in both files.

| File | Reference box | Exported box | Error | Origin |
| --- | --- | --- | ---: | --- |
| ball0 | (-108.50, -108.50, -107.91) to (108.50, 109.56, 107.91) | (-108.50, -108.50, -108.50) to (108.50, 109.56, 108.50) | 0.55% | (0, 0, 0) |
| ball1 | (-108.50, -108.50, -107.91) to (108.50, 109.56, 107.91) | (-108.50, -108.50, -108.50) to (108.50, 109.56, 108.50) | 0.55% | (0, 0, 0) |
| ball2 | (-108.50, -108.50, -107.91) to (108.50, 109.56, 107.91) | (-108.50, -108.50, -108.50) to (108.50, 109.56, 108.50) | 0.55% | (0, 0, 0) |
| ball3 | (-108.50, -108.50, -107.91) to (108.50, 109.56, 107.91) | (-108.50, -108.50, -108.50) to (108.50, 109.56, 108.50) | 0.55% | (0, 0, 0) |
| pin | (-60.50, -147.00, -60.50) to (60.50, 234.00, 60.50) | (-60.50, -147.00, -60.50) to (60.50, 234.00, 60.50) | 0.00% | (0, 0, 0) |
| bar | (-750.00, 20.00, -40.00) to (750.00, 1120.00, 45.00) | (-750.00, 20.00, -40.00) to (750.00, 1120.00, 45.00) | 0.00% | (0, 0, 0) |

## Colour and finish

All six GLBs embed the same 1024 × 1024 JPEG as their only base colour texture. The 14 UV islands cover 85.0% of the atlas with more than 13 pixels between them. All four balls share identical geometry. Each uses its own colour region. The sheet shows the imported files with emission shading and separate presentation shadows.

JPEG SHA-256 `8a413f9872427cc06d2dca3d63e95e27c0c18ca8052ff770b24deefdc65b1ffb`

The weakest detail is the grip depth at a grazing angle. The recesses are shallow to keep the original grip bounds, so the painted shadow does much of the work. The painted window reflections roll with the balls.

Run `node blender.mjs make.py` here to rebuild the atlas, models, renders and report.
