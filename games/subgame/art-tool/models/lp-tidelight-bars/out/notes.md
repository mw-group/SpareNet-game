# Tidelight · Causeway

All seven GLBs embed the same byte-for-byte 1024 × 1024 JPEG (quality 98) as base colour. Painted regions have a 5 px gutter on each side. Repeated materials reuse their coordinates. Light, wear, grain, lashings and occlusion are in the image.

| File | Triangles / cap | Mesh object → material | Shells across objects | Joined shells |
|---|---:|---|---:|---:|
| log | 1176 / 1370 | `hard` → `solid`, `soft` → `wax` | 3 | 1 |
| logWide | 3064 / 3120 | `hard` → `solid`, `soft` → `wax` | 9 | 1 |
| net | 2186 / 2280 | `hard` → `solid` | 1 | 1 |
| netWide | 4126 / 4670 | `hard` → `solid` | 1 | 1 |
| rock | 1152 / 1170 | `soft` → `wax` | 1 | 1 |
| stack | 840 / 910 | `soft` → `wax` | 1 | 1 |
| coral | 664 / 680 | `soft` → `wax` | 1 | 1 |

Shell counts weld matching positions at UV seams. Both logs divide one continuous skin at the moss boundary to preserve the two required objects. Each moss patch belongs to `soft` and shares its open rim with `hard`. Joining the boundaries gives one closed surface per file. The nets have real openings. The script found no self-intersections or open edges after welding. It also checked normals, UV margins and the 5 mm clearance between nonadjacent triangles facing the same way.

## Export comparison

`inspect_glb.py` read each output and the same-named reference. Object, mesh and assigned material names match for every row. All origins are (0, 0, 0) with identity transforms in both versions. Bounds below use glTF XYZ in metres, Y up. Error is the largest change in extent across the three axes.

| File | Original min | Original max | Export min | Export max | Error |
|---|---|---|---|---|---:|
| log | -1.0340 0.0360 -0.3565 | 1.0340 1.1685 0.3667 | -1.0340 0.0360 -0.3565 | 1.0340 1.1685 0.3666 | 0.009% |
| logWide | -3.3840 0.0361 -0.3705 | 3.3840 1.1697 0.3666 | -3.3840 0.0360 -0.3705 | 3.3840 1.1697 0.3666 | 0.013% |
| net | -1.3200 0.0000 -0.3200 | 1.3200 3.3900 0.3200 | -1.3200 0.0000 -0.3200 | 1.3200 3.3900 0.3200 | 0.000% |
| netWide | -3.8200 0.0000 -0.3200 | 3.8200 3.3900 0.3200 | -3.8200 0.0000 -0.3200 | 3.8200 3.3900 0.3200 | 0.000% |
| rock | -1.0620 -0.3892 -0.8298 | 1.0497 2.3304 0.7624 | -1.0620 -0.3892 -0.8298 | 1.0497 2.3304 0.7624 | 0.003% |
| stack | -2.5914 -1.4047 -1.9000 | 3.1215 5.2572 2.5159 | -2.5914 -1.4047 -1.9000 | 3.1215 5.2572 2.5159 | 0.002% |
| coral | -1.3650 -0.9014 -1.0156 | 1.4426 1.9380 0.9537 | -1.3650 -0.9014 -1.0156 | 1.4426 1.9380 0.9537 | 0.003% |

## Art review

The repeat in the long log’s grain is still visible from above. The coral forks look more angular in profile than I would like. At long range the fine rope twists merge into the net colour.

Rebuild everything from this workspace with `node blender.mjs make.py`. The presentation sheet uses the reimported textures through emission. Ground shadows are only on the sheet.
