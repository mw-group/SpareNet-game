# Breacher · cv-cop-2

| Export | Triangles | Connected shells¹ | Embedded textures |
|---|---:|---:|---|
| Main | 39,964 | 1 | Watch and head, each 3 × 4096² |
| Far | 8,964 | 1 | Watch, 3 × 1024² |

¹ Counted after rejoining matching position and skin data at UV and material boundaries. Both surfaces are closed. Height is 1.880 m, with the soles at the origin.

The 2,085,888-triangle sculpt supplies visibility, curvature and tangent normals. Both meshes use sRGB base colour, +Y tangent normals and linear occlusion, roughness and metallic in RGB order. All maps are embedded JPEGs at quality 95.

Minimum separation between UV island bounds is 28.9 px on Watch and 34.2 px on head. The harness, webbing and pouches share the garment surface. The two back keepers join the roll to the yoke.

## File comparison

The binary check against `refs/cv-moves.glb` passed. Both skeletons match all 40 joint names in order. Only the root carries the 1.88/1.78 height adjustment. All 42 main clip names, lengths, channel targets, times and values match exactly. The largest duration difference is 0 seconds. The far export contains no clips.

The exported skin reproduced both rest meshes within 0.01 mm. The deformation check evaluated all 1,551 keyed samples on each mesh and found finite positions throughout.

I reviewed three samples of every action with a temporary rifle on `hold.R`. The rifle is only in the review renders. I did not measure the 2 cm penetration limit at every intermediate pose.

## Remaining compromises

I would give the radio grille, boot laces and pouch fasteners more depth at extreme close range. The smallest details rely on the bake. The inside of the sleeve stretches at full reach and cloth compresses behind the knees in deep crouches. The far mesh softens the gloves and beard.

Rebuild with `node blender.mjs make.py` in this directory. The optional stages `-- check bake`, `-- reuse paint export` and `-- reuse audit sheet` allow separate Blender runs. `verify.py` reads the finished files to regenerate these comparisons.

<details><summary>Matched clip durations in seconds</summary>

| Clip | Reference | Export |
|---|---:|---:|
| `idle` | 3.200000 | 3.200000 |
| `walk-f` | 0.800000 | 0.800000 |
| `walk-b` | 0.800000 | 0.800000 |
| `walk-l` | 0.533333 | 0.533333 |
| `walk-r` | 0.533333 | 0.533333 |
| `run-f` | 0.533333 | 0.533333 |
| `run-b` | 0.533333 | 0.533333 |
| `run-l` | 0.533333 | 0.533333 |
| `run-r` | 0.533333 | 0.533333 |
| `crouch` | 3.000000 | 3.000000 |
| `crouch-f` | 0.733333 | 0.733333 |
| `crouch-b` | 0.733333 | 0.733333 |
| `crouch-l` | 0.533333 | 0.533333 |
| `crouch-r` | 0.533333 | 0.533333 |
| `jump` | 0.350000 | 0.350000 |
| `air` | 0.800000 | 0.800000 |
| `land` | 0.300000 | 0.300000 |
| `ladder` | 1.200000 | 1.200000 |
| `rifle-hold` | 2.000000 | 2.000000 |
| `rifle-fire` | 0.150000 | 0.150000 |
| `rifle-reload` | 2.400000 | 2.400000 |
| `pistol-hold` | 2.000000 | 2.000000 |
| `pistol-fire` | 0.150000 | 0.150000 |
| `pistol-reload` | 1.900000 | 1.900000 |
| `knife-hold` | 2.000000 | 2.000000 |
| `knife-cut` | 0.450000 | 0.450000 |
| `throw` | 0.600000 | 0.600000 |
| `carry-low` | 0.533333 | 0.533333 |
| `draw` | 0.500000 | 0.500000 |
| `aim-up` | 0.000000 | 0.000000 |
| `aim-down` | 0.000000 | 0.000000 |
| `work` | 2.000000 | 2.000000 |
| `hit-front` | 0.350000 | 0.350000 |
| `hit-back` | 0.350000 | 0.350000 |
| `out-front` | 1.433333 | 1.433333 |
| `out-back` | 1.533333 | 1.533333 |
| `out-side` | 1.400000 | 1.400000 |
| `out-crouch` | 1.266667 | 1.266667 |
| `glad` | 2.500000 | 2.500000 |
| `lost` | 2.500000 | 2.500000 |
| `stand-1` | 4.000000 | 4.000000 |
| `stand-2` | 4.000000 | 4.000000 |

</details>
