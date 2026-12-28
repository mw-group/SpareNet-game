# Blotter  /  Desk tools

5,042 triangles across twelve static props. All use the same 703,770-byte 1024 × 1024 RGB JPEG in the base colour slot of `solid`. The embedded bytes match across all files. The 45 atlas charts have 10 px minimum spacing and 5 px of colour bleed on each edge. Repeated parts reuse their paint.

## Export check

Compared the decoded GLBs with the namesake files in `refs/`. Each pass covers the mesh object and mesh data name `hard`, material `solid`, and an identity node at (0, 0, 0). No file has a light suffix. The table gives the exported box in metres in glTF X / Y / Z order, with +Y up and +Z corresponding to Blender −Y. Both corners match the reference within 0.00001 m. Error is the largest relative change in any dimension.

| File | Tris / limit | Shells | Size | Minimum | Maximum | Error | Names and origin |
|---|---:|---:|---|---|---|---:|---|
| pencil | 190 / 190 | 1 | 2.071 / 2.392 / 32.550 | -1.036 / -0.146 / -16.550 | 1.036 / 2.246 / 16.000 | 0.0000% | pass |
| pencil2 | 190 / 190 | 1 | 2.071 / 2.392 / 32.550 | -1.036 / -0.146 / -16.550 | 1.036 / 2.246 / 16.000 | 0.0000% | pass |
| brushes | 660 / 690 | 1 | 12.921 / 33.984 / 13.444 | -6.225 / 0 / -7.195 | 6.696 / 33.984 / 6.249 | 0.0000% | pass |
| jar | 770 / 900 | 1 | 12.235 / 32.527 / 11.832 | -5.534 / -0.481 / -5.935 | 6.702 / 32.045 / 5.896 | 0.0000% | pass |
| inkwell | 348 / 360 | 1 | 10.140 / 11.300 / 10.400 | -5.070 / 0 / -5.200 | 5.070 / 11.300 / 5.200 | 0.0000% | pass |
| scissors | 612 / 620 | 2 | 14.000 / 1.486 / 17.100 | -7.000 / 0.007 / -2.000 | 7.000 / 1.494 / 15.100 | 0.0000% | pass |
| stapler | 228 / 240 | 1 | 4.400 / 5.503 / 17.162 | -2.200 / 0 / -8.500 | 2.200 / 5.503 / 8.662 | 0.0000% | pass |
| sharpener | 228 / 250 | 1 | 4.730 / 3.950 / 3.200 | -2.365 / 0 / -1.600 | 2.365 / 3.950 / 1.600 | 0.0000% | pass |
| tape | 560 / 560 | 1 | 9.898 / 3.400 / 10.000 | -4.949 / -0.100 / -5.000 | 4.949 / 3.300 / 5.000 | 0.0000% | pass |
| tapeup | 720 / 730 | 1 | 10.079 / 10.060 / 3.400 | -5.040 / 0 / -1.700 | 5.040 / 10.060 / 1.700 | 0.0000% | pass |
| tube | 364 / 370 | 2 | 7.083 / 3.383 / 19.100 | -2.300 / 0 / -8.200 | 4.783 / 3.383 / 10.900 | 0.0000% | pass |
| eraser | 172 / 200 | 1 | 3.820 / 2.600 / 7.400 | -1.910 / -0.100 / -3.700 | 1.910 / 2.500 / 3.700 | 0.0000% | pass |

Shells count connected surfaces after rejoining coincident vertices at UV and normal splits. Each brush meets the rinse water at a cut edge. The pencils and ruler meet matching openings in the jar floor. The two scissor halves and the loose paint beside the tube remain separate. All meshes passed closed-edge, winding, triangle intersection and 4 cm clearance checks for non-adjacent faces with similar normals. Shortest triangle edge is 6.8 cm.

## Art review

The short scissor blades are a compromise with the original footprint. The ruler graduations and foil crimp soften first at racing distance. I kept the slightly buried bases and the offset paint dab to preserve placement.

Run `node blender.mjs make.py` from the project folder to regenerate the set. The optional `proof` argument renders additional inspection views in `tmp/`.
