# Windbend roadside models

All eight GLBs share one byte-identical 1024 × 1024 JPEG base colour atlas, saved at quality 98. Repeated boughs and bark reuse the same painted regions. Distinct atlas panels have 10 px gutters.

## Export checks

Compared the decoded vertices and scene data of each export with its matching reference. Bounds are in metres in GLB order (X, Y up, Z). The name columns show the matching object, mesh and material. All origins are at (0, 0, 0) with identity transforms.

| File | Triangles / limit | Shells | Object / mesh | Material | Minimum XYZ | Maximum XYZ | Origin and bounds |
|---|---|---|---|---|---|---|---|
| bamboo.glb | 290 / 290 | 5 | hard / hard | solid | -2.127, -0.205, -1.538 | 2.348, 9.005, 1.325 | Match |
| cedar.glb | 190 / 190 | 1 | hard / hard | solid | -2.700, -0.400, -2.700 | 2.700, 15.000, 2.700 | Match |
| cedar2.glb | 160 / 160 | 1 | hard / hard | solid | -2.400, -0.400, -2.400 | 2.400, 11.500, 2.400 | Match |
| fir.glb | 156 / 160 | 1 | hard / hard | solid | -2.500, -0.400, -2.500 | 2.500, 9.500, 2.500 | Match |
| fir2.glb | 126 / 130 | 1 | hard / hard | solid | -2.000, -0.400, -2.000 | 2.000, 6.500, 2.000 | Match |
| maple.glb | 160 / 160 | 1 | hard / hard | solid | -2.171, -0.300, -1.370 | 2.197, 5.685, 1.520 | Match |
| pine.glb | 210 / 210 | 1 | hard / hard | solid | -2.220, -0.300, -1.455 | 2.171, 7.092, 1.615 | Match |
| moss.glb | 180 / 180 | 1 | hard / hard | solid | -1.128, -0.712, -0.999 | 1.478, 1.352, 0.999 | Match |

Shells are counted after welding identical positions across UV seams. Each bamboo cane is one shell. All shells are closed. The checks found no intersections or gaps under 4 cm between nonadjacent faces pointing the same way.

The sheet shows the exposed portions above the road surface. The GLBs include the full underground depth of each reference.

## Art review

The bamboo fans are sparse from the side. Close up, the pine’s top tuft stretches the painted needles, and the cedar repeats some highlights between tiers.

Rebuild with `node blender.mjs make.py`.
