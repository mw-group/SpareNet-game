# Windbend roadside set

## Export check

Each row compares the final GLB with its namesake in `refs/`. Sizes are in metres in Blender X × Y × Z order. Δ is the largest absolute difference across all six bounding planes. Names and origins match in every row. The mesh node and its mesh data both carry the name `hard`.

| Asset | Triangles / limit | Shells | Size (m) | Base Z (m) | Max Δ (m) | Mesh / material | Origin (m) |
|---|---:|---:|---|---:|---:|---|---|
| bush | 117 / 120 | 1 | 2.300 × 1.845 × 1.000 | -0.100 | 0.000000 | hard / solid | (0, 0, 0) |
| bush2 | 187 / 200 | 8 | 2.044 × 1.640 × 0.900 | -0.100 | 0.000000 | hard / solid | (0, 0, 0) |
| tea | 78 / 80 | 1 | 4.200 × 1.600 × 1.600 | -0.800 | 0.000000 | hard / solid | (0, 0, 0) |
| fern | 114 / 120 | 1 | 1.906 × 1.997 × 0.785 | +0.075 | 0.000000 | hard / solid | (0, 0, 0) |
| cactus | 170 / 170 | 2 | 2.127 × 0.646 × 3.500 | -0.300 | 0.000000 | hard / solid | (0, 0, 0) |
| dry | 107 / 110 | 1 | 1.567 × 1.512 × 3.116 | -0.210 | 0.000000 | hard / solid | (0, 0, 0) |
| boulder | 140 / 150 | 1 | 3.817 × 2.943 × 3.128 | -0.928 | 0.000000 | hard / solid | (0, 0, 0) |
| boulder2 | 140 / 150 | 1 | 2.346 × 1.997 × 1.640 | -0.640 | 0.000000 | hard / solid | (0, 0, 0) |
| rock | 140 / 150 | 1 | 2.904 × 2.207 × 2.508 | -0.808 | 0.000000 | hard / solid | (0, 0, 0) |
| crag | 158 / 180 | 1 | 5.621 × 4.259 × 5.008 | -1.264 | 0.000000 | hard / solid | (0, 0, 0) |
| pillar | 272 / 280 | 1 | 16.428 × 14.420 × 29.600 | -3.000 | 0.000000 | hard / solid | (0, 0, 0) |
| pillar2 | 272 / 280 | 1 | 21.122 × 18.540 × 20.600 | -3.000 | 0.000000 | hard / solid | (0, 0, 0) |

Shell counts weld position duplicates at UV seams. The flowering shrub has seven blossoms and the cactus has one. All other surfaces form one shell per asset. The planting perimeter is open. The slight clearance under the fern and the below-ground skirts on the other props follow the originals.

## Shared color map

All twelve exports contain the same 1024 × 1024 JPEG (624,764 bytes, quality 98). SHA-256 `8a655c0a69583c4f4155a4b4f1d6d401383c65953f8b6b72de7e2721c09dfadf`. The script also matched the UVs of every triangle shared by each numbered pair. The flowers and fern blades reuse their respective charts. Atlas charts cover 79.2% of the image counting identical UV triangles once. Separate rectangles have 11 pixels of spacing between UV boundaries and extended color around the edges.

Every file has one indexed primitive, an identity transform, +Y up, normals and one UV set. Only base color is textured. The sheet uses emission to show the game colors and stops at the Z = 0 ground plane. Each pair of views is framed individually. No vertex colors, animations, morphs, compression extensions, lights or cameras are included.

Checks found no edges crossing face interiors. Among triangle pairs with no shared vertex and normals less than 60° apart, the minimum separation was 5.55 cm. The shortest edge was 8.81 cm and the smallest triangle altitude was 4.45 cm.

## Art review

The small blossoms read mainly as pink accents from the road. The tightest cactus bends and the dry tree forks still show some angular transitions up close.

Rebuild from this directory with `node blender.mjs make.py`. For the extra inspection renders, use `node blender.mjs make.py -- views`.
