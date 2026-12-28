# Snow festival obstacles

All eight GLBs embed the same 1024 × 1024 JPEG as their only base colour texture. Repeated motifs reuse UVs. Each painted region has six pixels of edge bleed on each side, leaving 12 pixels between regions.

JPEG SHA-256 `4f582f7c4e3ae1d45d71af359bfcca5b280a327c7f1d054dba9353163943e114`

| Model | Triangles / limit | Loose shells | Parts by material | Names and origin | Largest size change |
|---|---:|---:|---:|---|---:|
| crate | 1806 / 1840 | 1 | 3 | Match | 0.430% |
| crateGo | 1806 / 1860 | 1 | 3 | Match | 0.430% |
| fence | 1888 / 2020 | 1 | 18 | Match | 0.271% |
| fenceGo | 1876 / 2070 | 1 | 18 | Match | 0.271% |
| ice | 1752 / 1760 | 1 | 20 | Match | 0.130% |
| iceGo | 1740 / 1810 | 1 | 20 | Match | 0.130% |
| wall | 3468 / 3960 | 1 | 3 | Match | 0.274% |
| arch | 5318 / 5510 | 1 | 15 | Match | 0.360% |

Shells count connected surfaces after welding equal positions across object, UV and normal splits. The parts column counts connected patches before joining material boundaries. Each assembled model is closed with no loose fragments. The build checks intersections in Blender. The file check also searches disjoint triangles for same-facing surfaces closer than 5 mm.

## Reference comparison

The check reads both files in each pair. All mesh object, mesh data and material names match. The objects pair `soft` with `wax`, `hard` with `solid` and `hard-light` with `lit_shine`. The last pair uses mesh data `hard.001` and is absent from both walls.

Every node has identity transforms at (0, 0, 0). The badges and stars face glTF −Z (Blender +Y), as in the originals. The wall runs along Z with its marker at the negative end. Dimensions below use glTF X, Y, Z in metres with Y up. The final column gives percentage changes in span.

| File | Reference min → max | Export min → max | ΔX / ΔY / ΔZ (%) |
|---|---|---|---|
| crate | (-0.690, -0.040, -0.735) → (0.690, 1.369, 0.690) | (-0.693, -0.040, -0.735) → (0.693, 1.369, 0.693) | +0.430 / +0.020 / +0.206 |
| crateGo | (-0.690, -0.040, -0.740) → (0.690, 1.369, 0.690) | (-0.693, -0.040, -0.735) → (0.693, 1.369, 0.693) | +0.430 / +0.020 / -0.144 |
| fence | (-3.738, -0.264, -0.272) → (3.738, 3.170, 0.281) | (-3.738, -0.264, -0.273) → (3.738, 3.170, 0.281) | +0.006 / +0.011 / +0.271 |
| fenceGo | (-3.738, -0.265, -0.272) → (3.738, 3.170, 0.281) | (-3.738, -0.264, -0.273) → (3.738, 3.170, 0.281) | +0.006 / -0.018 / +0.271 |
| ice | (-3.637, -0.212, -0.796) → (3.645, 3.720, 0.430) | (-3.636, -0.211, -0.791) → (3.636, 3.720, 0.434) | -0.130 / -0.019 / -0.071 |
| iceGo | (-3.637, -0.212, -0.796) → (3.645, 3.720, 0.430) | (-3.636, -0.211, -0.791) → (3.636, 3.720, 0.434) | -0.130 / -0.019 / -0.071 |
| wall | (-0.621, -0.250, -3.601) → (0.621, 2.750, 3.599) | (-0.620, -0.250, -3.587) → (0.620, 2.750, 3.594) | -0.122 / +0.000 / -0.274 |
| arch | (-7.304, -0.350, -0.713) → (7.299, 6.504, 0.650) | (-7.284, -0.350, -0.715) → (7.284, 6.529, 0.653) | -0.238 / +0.360 / +0.353 |

## Art review

The ice reflections still repeat across the six columns. At 40 m the crate’s small brass studs disappear, but the red bar and green disc remain distinct. The two crate backs match the unmarked backs of the originals.

Run `node blender.mjs make.py` to rebuild the atlas, all models, sheet and checks. The sheet uses emission renders of the reimported files. Its ground shadows are for presentation only.
