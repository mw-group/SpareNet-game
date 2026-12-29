# Canyon Vault

A 62 × 46 m four-on-four blockout. West is −X, north is −Z, and Y is up. Yaw is clockwise in degrees from north. The origin is the yard centre on the main floor. The gallery and bridge are at +3 m and the pipe trench at −2.5 m.

## Build

- Blender 5.1 • 5,656 triangles • 12 room meshes • 16 low covers at 1 m and 11 high covers at 1.9 m.
- 44 edge-connected shells counted within objects. Welding coincident positions across the entire export gives 1 closed shell with 0 unmatched or non-manifold edges. Cover shares cut edges with the floor. Rebuild after moving it to close the old footprint.
- One embedded 1024 × 1024 high-quality JPEG, one unlit Base Color material, reused paint swatches with 10 px or more of padding per side, 1 m grid. The file includes normals and UVs.
- Run `node blender.mjs make.py` from the project directory. It rebuilds the walk survey, mesh, atlas, renders and deliverables using the six saved source paintings in `paintings/`.

## Opening runs

A 0.35 m radius, 1.8 m tall walker searched the solid bounds and ramp planes on a 10 cm grid. Paths were straightened with clearance tests. Times use 3D distance at 5 m/s without jumps, acceleration or the 35 s drill. Arrival means reaching the centre point. Each side has four starts in JSON order.

| Start | Yard (s) | A (s) | B (s) |
|---|---:|---:|---:|
| Police 1 | 8.506 | 7.833 | 7.223 |
| Police 2 | 8.723 | 7.548 | 7.494 |
| Police 3 | 8.344 | 7.843 | 7.170 |
| Police 4 | 8.569 | 7.563 | 7.448 |
| Robbers 1 | 8.540 | 10.058 | 9.922 |
| Robbers 2 | 8.746 | 10.321 | 9.671 |
| Robbers 3 | 8.365 | 9.975 | 9.872 |
| Robbers 4 | 8.601 | 10.244 | 9.577 |

First police arrival leads by **2.43 s at A** and **2.41 s at B**. All start pairings give a 2–3 s lead. Yard arrivals span 8.34–8.75 s.

| Walk through points in plan.json | Metres | Seconds |
|---|---:|---:|
| Offices to lab via A | 89.16 | 17.83 |
| Gate to canal via centre | 84.27 | 16.86 |
| Trench to dock via B | 86.00 | 17.20 |
| Centre to A via north ramp | 45.94 | 9.19 |
| Centre to B via south ramp | 44.71 | 8.94 |
| A to B via bridge | 70.70 | 14.14 |
| Canal to A via yard centre and gallery | 88.64 | 17.73 |
| Canal to B via yard centre and gallery | 87.41 | 17.48 |

The three full lanes connect spawn 1 on each side. Both halls have a direct east approach, an upper entrance off the yard and a west police return. All 14 thresholds passed. The narrowest is 2.05 m and the lowest is 2.60 m. Maximum ramp slope is 26.57°. A second check against the GLB triangles confirmed floor support and headroom along all 32 polylines at intervals of 2.5 cm or less.

## Sight checks

The search reached 166,965 walking positions. All had sight to another reachable standing player 2–9 m away. The longest-ray search used 13,936 locations on a 40 cm grid with extra boundary samples. Equal-height maxima were refined locally at 10 cm. A narrow unsampled angle could be longer.

| Eye height above floor | Longest clear segment |
|---|---:|
| Standing 1.65 m | 40.22 m |
| Crouched 1.05 m | 40.22 m |
| Jump apex 2.65 m | 41.33 m |
| Mixed heights | 41.29 m |

All four measured rays also cleared the GLB triangles. Standing sight runs diagonally across the crane yard. The jump ray runs from offices down to the trench. The JSON includes both endpoints and the hold positions. At A the gallery parapet protects a defender while the floor beside the low case exposes both flanks. At B the breaker protects the cage approach while the turbine aisle is exposed. Both pairs of positions passed visibility checks to the corresponding goal.

## Playtest concerns

The upper rotation is long on foot. I would test how often players use the gallery before shortening it. The bridge panes above the sill are open for play, and the paintings add glazing and ceilings. Collision uses conservative boxes for the turbine and cliff silhouettes. The drill timing and police removal are gameplay metadata for the host game.
