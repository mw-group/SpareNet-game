# Island harbour

Blender 5.1 · metres · glTF +Y up · unlit base colour

All seven exports contain the same 1024 × 1024 JPEG, verified byte for byte. The shared trim sheet uses 12 px gutters with extended edge colours. Matching boards and fittings reuse the same UV regions.

| Model | Triangles / cap | Shells | Largest span change | Object, mesh, material and origin |
|---|---:|---:|---:|---|
| ferry | 1656 / 1660 | 3 | 0.002% | Match |
| bibiboat | 682 / 690 | 1 | 0.011% | Match |
| rowboat | 320 / 330 | 5 | 0.017% | Match |
| buoy | 216 / 230 | 1 | 0.114% | Match |
| pier0 | 1068 / 1070 | 1 | 0.008% | Match |
| pier1 | 2444 / 3000 | 1 | 0.222% | Match |
| bridge | 2620 / 2670 | 1 | 0.033% | Match |

Every file retains `hard` with `solid`. The ferry also retains `hard-light` with `lit_shine` for the ten saloon windows and pilot windscreen. Its lit panels share the edges of the window openings.

Shells are connected surfaces after welding coincident positions across UV, normal and material splits. The ferry has two separate lifebuoys. The rowboat has two removable thwarts and two oars. All shells are closed. No non-adjacent triangle intersections were found.

## Bounds in metres

The audit reads the vertices in each GLB and its reference. Each pair gives the minimum and maximum in glTF X, Y, Z order. All node transforms are identity in both versions, including the offset piers.

| Model | Reference | Export |
|---|---|---|
| ferry | (-2.0000, 0.0000, -5.2622) to (2.0000, 6.6001, 5.4570) | (-2.0000, 0.0000, -5.2620) to (2.0000, 6.6000, 5.4570) |
| ↳ hard-light | (-1.4849, 2.5498, -3.1099) to (1.4849, 4.7251, 1.5098) | (-1.4827, 2.5494, -3.1054) to (1.4827, 4.7246, 1.5054) |
| bibiboat | (-0.8501, -0.0000, -1.8242) to (0.8501, 1.5850, 1.8599) | (-0.8500, 0.0000, -1.8240) to (0.8500, 1.5850, 1.8600) |
| rowboat | (-0.9766, 0.0000, -1.2480) to (0.9766, 0.6260, 1.2598) | (-0.9767, 0.0000, -1.2480) to (0.9767, 0.6260, 1.2600) |
| buoy | (-0.1143, -0.1001, -0.1201) to (0.1143, 0.2998, 0.1201) | (-0.1141, -0.1000, -0.1200) to (0.1141, 0.3000, 0.1200) |
| pier0 | (-1.4116, -1.9800, 0.0898) to (1.4102, 1.1958, 10.9102) | (-1.4120, -1.9800, 0.0900) to (1.4100, 1.1960, 10.9100) |
| pier1 | (-1.4302, -1.9800, -0.5913) to (1.4302, 1.4399, 11.0972) | (-1.4270, -1.9800, -0.5910) to (1.4270, 1.4400, 11.0970) |
| bridge | (-6.5786, -2.2002, -0.7949) to (6.5786, 1.5000, 0.7876) | (-6.5790, -2.2000, -0.7910) to (6.5790, 1.5000, 0.7910) |

## Art notes

The broken pier has exposed runners to support the remaining boards. The rope curves and market fruit still show facets at close range, and the smallest sun marks soften at 12 m.

Rebuild from the project directory with `node blender.mjs make.py`. The script renders the references, builds the shared atlas and meshes, exports, reimports for unlit proofs and checks the GLBs.

JPEG SHA-256 `716cf4cfb873e4a3537c630a87abb419ab9b0640391e3daf5b07ccba7a3b7c63`
