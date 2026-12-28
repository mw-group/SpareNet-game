# Billiard cloth

The build script checked each exported GLB against its namesake in `refs/`. Object, mesh and material names match throughout. Each file has one closed, outward-facing shell and fits the 2,990-triangle limit.

| File | Object / mesh | Material | Triangles | Shells | Largest size change | Origin |
| --- | --- | --- | ---: | ---: | ---: | --- |
| felt-blue.glb | `felt` / `felt` | `felt-blue_shine` | 2,840 | 1 | 0.000% | Match |
| felt-green.glb | `felt` / `felt` | `felt-green_shine` | 2,840 | 1 | 0.000% | Match |
| felt-sand.glb | `felt` / `felt` | `felt-sand_shine` | 2,840 | 1 | 0.000% | Match |
| felt-wine.glb | `felt` / `felt` | `felt-wine_shine` | 2,840 | 1 | 0.000% | Match |

All four pairs have the same **2.660 × 1.390 × 0.082 m** box in Blender. The playing surface stays at Z = 0, with the cushion crowns at +42 mm and the underside at −40 mm. Both sets use identity transforms at (0, 0, 0). The exported +Y-up bounds in metres run from (−1.330, −0.040, −0.695) to (1.330, 0.042, 0.695).

Every file contains the same **1024 × 1024 JPEG** in Base Color, verified byte for byte. Each colour occupies a fixed quarter of the atlas. The panels and cushion runs reuse mirrored UVs with a minimum of 10.9 px between distinct patches. The sheet uses unlit renders of the exports with shadows added to the background only.

**Trade-off** — At cue distance the nap is softer than the embroidery, and the mirrored wear can be spotted in a straight overhead view.
