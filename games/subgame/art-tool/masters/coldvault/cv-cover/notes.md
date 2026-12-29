# Canyon Research Station · Cover

Each GLB embeds the same three 4096 × 4096 JPEGs at quality 95. Base colour is sRGB. The tangent normal uses +Y. The linear ORM channels are occlusion, roughness and metallic, in that order. The shared material is Station.

| Model | Triangles | Budget | Loose shells | Width × depth × height (m) |
| --- | ---: | ---: | ---: | --- |
| crate | 2,812 | 3,200 | 1 | 1.20 × 1.20 × 1.20 |
| crate-low | 3,000 | 3,200 | 1 | 1.60 × 1.00 × 1.00 |
| crate-steel | 3,838 | 4,800 | 13 | 2.00 × 1.00 × 1.00 |
| container | 7,178 | 7,200 | 19 | 3.00 × 2.40 × 2.50 |
| barrel | 2,692 | 2,800 | 1 | 0.60 × 0.60 × 0.90 |
| barrel-three | 5,224 | 5,600 | 7 | 1.30 × 1.30 × 1.05 |
| barrier | 1,920 | 2,400 | 1 | 2.20 × 0.60 × 1.00 |
| sandbags | 7,080 | 7,200 | 18 | 2.40 × 0.70 × 1.00 |
| pallets | 3,744 | 4,000 | 6 | 1.20 × 1.00 × 1.00 |
| gold | 5,536 | 5,600 | 116 | 1.40 × 0.90 × 1.30 |

Shells count connected surfaces after joining UV splits by position. The trolley contains 100 individual ingots. Each pallet is one connected piece with open fork channels. All ten are static and stand on their bottom centres.

## Close-up limits

The 20-pixel gutters separate reusable material strips. Grain, chips and sack folds repeat. Contact shade is averaged across shared surfaces. A few narrow bevels, cloth ends and undersides fall below 12 px/cm.

Rebuild with `node blender.mjs make.py` from the project root. The high meshes are saved in `hd/masters.blend`. The per-texel relief, curvature and occlusion sources are in `hd/relief/`.
