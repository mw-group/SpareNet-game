# Canyon Research Station · Yard

Each texture set has three 4096 × 4096 maps. Base colour is sRGB, normals are tangent space (+Y), and ORM packs occlusion, roughness and metallic in RGB. JPEG quality is 95 with 4:4:4 sampling. The yard set uses RGBA PNG for the cutouts. Only the work lamp glass uses `Depot_shine`.

The two sides of each vehicle have independent body paint and wear. The two rocks share the bluff set. Yard and bluff images are byte-identical within their respective groups.

| Model | Triangles | Limit | Shells | Width × depth × height (m) | Texture sets | Median px/cm | Panel min px/cm |
|---|---:|---:|---:|---:|---|---:|---:|
| van-police | 18,102 | 20,800 | 163 | 2.1 × 5.4 × 2.5 | armor + carrier | 13.1 | 8.2 |
| truck-robbers | 18,824 | 20,800 | 148 | 2.1 × 5.6 × 2.3 | recovery + load | 13.1 | 8.2 |
| car-wreck | 11,022 | 14,400 | 110 | 1.7 × 4.4 × 1.35 | saloon + oxidation | 13.2 | 8.2 |
| gate | 5,860 | 7,200 | 99 | 5 × 0.36 × 3 | yard | 12.3 | 9.4 |
| fence | 2,092 | 2,400 | 32 | 3 × 0.27 × 2.6 | yard | 12.2 | 12.2 |
| lamp | 1,774 | 3,200 | 53 | 1.5 × 0.56 × 5 | yard | 25.8 | 10.4 |
| lamp-work | 2,398 | 4,000 | 46 | 0.99 × 0.94 × 1.7 | yard | 41.3 | 13.7 |
| rock-a | 3,476 | 4,000 | 1 | 2.6 × 1.99 × 1.9 | bluff | 13.2 | 8.2 |
| rock-b | 2,826 | 3,200 | 1 | 1.8 × 1.28 × 1 | bluff | 18.4 | 12.2 |
| scrub | 1,126 | 1,600 | 13 | 1.23 × 1.12 × 1 | yard | 14.7 | 11.8 |
| barrier-arm | 1,734 | 3,200 | 29 | 4 × 0.45 × 1.22 | yard | 19.1 | 8.2 |
| booth | 5,834 | 11,200 | 166 | 1.8 × 1.8 × 2.6 | security | 14.9 | 8.2 |

The lowest individual triangle measures 8.17 px/cm.

Density is measured from exported UV and triangle areas, weighted by surface area. Area density does not measure stretching along individual axes. The panel minimum covers individual triangles of at least 100 cm². Shell counts precede UV and normal splits. Each close view measures one metre along the lens axis to the first surface.

## Close-up limits

Repeated trim, tyre moulds and some sandstone layers are visible up close. Glass reflections are fixed. The mounting hardware retains some intersections at joins.

## Rebuild

Run `node blender.mjs make.py` here. Add `-- masters` to save the high meshes to `tmp/high.blend`. Use `-- roundtrip` to reimport all twelve and `python3 check_mesh.py` for sampled clearance checks. The source art and prompts are in `art/`.
