# Galley food

The checks below read the finished GLBs and the corresponding reference files. Dimensions are in metres in Blender X, Y, Z order. Box error is the largest change to any of the six bounds. Each object and mesh datablock has the listed name.

| Model | Triangles / cap | Shells | Mesh | Material | Size | Box error | Origin |
|---|---:|---:|---|---|---|---:|---|
| leek-raw | 540 / 550 | 1 | soft | wax | 0.7222 × 0.2295 × 0.1992 | 0.000 mm | match |
| leek-cut | 560 / 580 | 7 | hard | solid | 0.4023 × 0.3213 × 0.1284 | 0.000 mm | match |
| tomato-raw | 544 / 550 | 2 | soft | wax | 0.3911 × 0.3887 × 0.3384 | 0.000 mm | match |
| tomato-cut | 480 / 480 | 4 | hard | solid | 0.5352 × 0.2598 × 0.1284 | 0.000 mm | match |
| potato-raw | 396 / 400 | 1 | soft | wax | 0.4531 × 0.2988 × 0.2573 | 0.000 mm | match |
| potato-cut | 480 / 480 | 4 | hard | solid | 0.5156 × 0.2402 × 0.1235 | 0.000 mm | match |
| potato-boiled | 384 / 400 | 4 | soft | wax | 0.3638 × 0.3486 × 0.2104 | 0.000 mm | match |
| potato-fried | 448 / 510 | 7 | hard | solid | 0.4009 × 0.3330 × 0.1260 | 0.000 mm | match |
| noodle-raw | 400 / 400 | 1 | soft | wax | 0.5806 × 0.2808 × 0.1504 | 0.000 mm | match |
| noodle-boiled | 900 / 910 | 1 | soft | wax | 0.3726 × 0.3794 × 0.1660 | 0.000 mm | match |
| rice-raw | 392 / 400 | 1 | soft | wax | 0.3882 × 0.3501 × 0.2979 | 0.000 mm | match |
| rice-boiled | 442 / 550 | 1 | soft | wax | 0.3818 × 0.3589 × 0.2456 | 0.000 mm | match |

All names and material assignments match. The files have identity transforms, a local origin of (0, 0, 0) and glTF +Y up. The original offsets, including the low rice bases, are preserved. Shells are counted after welding identical positions at UV seams. No open edges or triangle intersections were detected. The shortest edge measures 10.45 mm.

The set shares one 1024 × 1024 JPEG, quality 98. Its embedded bytes match across all twelve files. All colour, highlights and occlusion are baked into base colour. The meshes carry normals and UVs and no vertex colours. The sheet uses an emission shader with a separate contact shadow for presentation.

Blender 5.1 re-imported all twelve files. The 106 UV islands cover 68.9% of the atlas before padding. The minimum gap between their bounding rectangles is 12 pixels. No disjoint triangles facing within 31° of each other were found less than 5 mm apart.

Shared JPEG SHA-256 `039d2e863a3ce1154cd9f2e4ecc86418d622978605263822c412a0c17f654a50`

## Art notes

The cooked noodle turns are still faceted at close range. Some of the rice grains stretch at the base of the mound. The smallest seeds and stitches merge at game distance.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The original GLBs supply names and bounding boxes. The mesh cages and painted atlas are generated from scratch.
