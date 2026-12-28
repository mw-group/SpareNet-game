# Low tide volleyball

Each file embeds the same **1024 × 1024** JPEG at quality 99. All surfaces use the base colour alone. The atlas reserves 13 px between neighbouring swatches. Repeated parts share UVs.

Shared JPEG SHA-256 `6c9378c4e162578fb89e25ee885aaf46dfdaf234ac46a2ed34733fc151518811`

## Binary read-back

Compared with the corresponding files in `refs/`. Sizes are in metres in exported X, Y, Z order with Y up. The last column gives the largest change in any axis length. Shells count connected surfaces after welding matching positions across UVs and material boundaries.

| File | Triangles / cap | Shells | Size | Max change |
|---|---:|---:|---|---:|
| ball | 816 / 860 | 1 | 2.0002, 2.0400, 2.0002 | 0.00000% |
| crab | 548 / 550 | 1 | 0.6551, 0.3393, 0.4086 | 0.00015% |
| star | 210 / 220 | 1 | 0.4043, 0.0700, 0.4251 | 0.00005% |
| bench | 264 / 270 | 1 | 3.1277, 0.7200, 0.5000 | 0.00002% |
| net | 1016 / 1140 | 1 | 0.2029, 3.2200, 10.7000 | 0.00020% |
| mesh | 914 / 940 | 1 | 0.0120, 0.9400, 8.1500 | 0.00000% |
| post | 324 / 340 | 1 | 1.1417, 4.5019, 0.7400 | 0.00028% |
| parasol | 318 / 320 | 3 | 3.5000, 3.0105, 3.5000 | 0.00008% |
| parasol2 | 318 / 320 | 3 | 3.5000, 3.0105, 3.5000 | 0.00008% |

All object, mesh and material names and assignments match. Every node has the reference identity transform and origin (0, 0, 0). The bounds below are measured from that origin. The last column gives the maximum absolute difference from either reference corner, in millimetres.

| File | Object | Mesh | Material | Minimum | Maximum | Δ mm |
|---|---|---|---|---|---|---:|
| ball | `hard` | `hard` | `all_shine` | -1.0001, -1.0200, -1.0001 | 1.0001, 1.0200, 1.0001 | 0.000 |
| crab | `soft` | `soft` | `wax` | -0.3263, 0.0034, -0.2327 | 0.3288, 0.3427, 0.1759 | 0.000 |
| star | `hard` | `hard` | `solid` | -0.1831, 0.0050, -0.2126 | 0.2212, 0.0750, 0.2126 | 0.001 |
| bench | `hard` | `hard` | `solid` | -1.5165, -0.0700, -0.2300 | 1.6112, 0.6500, 0.2700 | 0.001 |
| net | `hard` | `hard` | `solid` | -0.1014, -0.3000, -5.3500 | 0.1014, 2.9200, 5.3500 | 0.000 |
| mesh | `hard` | `hard` | `solid` | -0.0060, 1.2000, -4.0750 | 0.0060, 2.1400, 4.0750 | 0.000 |
| post | `hard` | `hard` | `solid` | -0.1098, -0.4009, -0.1500 | 0.8300, 4.1010, 0.1500 | 0.004 |
| post | `hard-light` | `hard.001` | `lit_shine` | 0.3281, 2.9000, -0.3700 | 1.0319, 3.7400, 0.3700 | 0.001 |
| parasol | `hard` | `hard` | `solid` | -1.5300, -0.2023, -1.7500 | 1.9700, 2.8082, 1.7500 | 0.003 |
| parasol2 | `hard` | `hard` | `solid` | -1.5300, -0.2023, -1.7500 | 1.9700, 2.8082, 1.7500 | 0.003 |

All triangle budgets pass. Every primitive has normals and UVs. No vertex colours, intersecting non-adjacent triangles, cameras, lights, morphs or compression extensions were found. The post has two shells in `hard` and one in `hard-light`. They meet at the lantern rims. Each parasol has three shells for the canopy and stem, mat, and pail.

## Art notes

The crab faces the same direction as its reference, with its claws towards Blender +Y. The ball keeps its full game scale. The two parasols share geometry.

The mesh is a single two-sided weave with 12 mm of relief. I used fewer, wider cords to keep the grid legible on a phone. It looks thin from directly along the net. The crab’s eyes and claw tips still show facets in close-ups.
