# Island garden

The six GLBs use the same embedded 1024 × 1024 JPEG at quality 98. The build compared the image bytes in every file. Each painted region has five pixels of edge padding per side, leaving ten pixels between regions. Matching details reuse the same UVs.

JPEG SHA-256 `c280e796545c34b0272d9cf419cafd7a41fb4025a7735d13859ca1469ab270f9`

## Export checks

The build compared each exported node and mesh name, material assignment, transform and bounding box with its reference. All six files reimported into Blender. Dimensions are width × height × depth in metres, in glTF XYZ order. Box error is the largest difference between corresponding minimum or maximum coordinates across all meshes.

| File | Triangles / limit | Shells | Dimensions | Max box error | Origin | Mesh and material names |
| --- | ---: | ---: | --- | ---: | --- | --- |
| x-birdbath.glb | 780 / 790 | 4 (3 + 1) | 1.0435 × 1.1499 × 1.0400 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid`, `hard-light` → `lit_shine` ✓ |
| x-castle.glb | 876 / 880 | 6 | 1.8789 × 1.8599 × 1.3599 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid` ✓ |
| x-flowers.glb | 2028 / 2060 | 17 | 2.5000 × 0.7783 × 0.7998 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid` ✓ |
| x-garland.glb | 1204 / 1210 | 9 (3 + 6) | 4.4004 × 2.7998 × 0.3799 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid`, `hard-light` → `lit_shine` ✓ |
| x-hammock.glb | 752 / 770 | 12 | 3.4404 × 1.5757 × 0.8604 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid` ✓ |
| x-parasol.glb | 2652 / 2680 | 3 | 2.2695 × 2.2100 × 2.3457 | 0.000 mm | (0, 0, 0) ✓ | `hard` → `solid` ✓ |

Shells are counted per mesh after joining identical positions across UV seams. The two counts in parentheses give the solid and glowing parts in order. The water and lanterns retain their own draw calls. All transforms are applied, with +Y up in glTF and the front facing Blender’s −Y.

## Art review

The lanterns still look a little angular at close range. From the side, the petals show their low polygon count. I kept the detail in the colour map for the overhead game view.

Rebuild with `node blender.mjs make.py`. Run `node blender.mjs make.py view check` for front, side, rear, oblique and distance views. The sheet adds soft ground shadows for presentation only.
