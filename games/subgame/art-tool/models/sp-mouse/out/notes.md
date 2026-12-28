# Mulberry · snowball mouse

- 5418 triangles across `body` and `team`. One 1024 × 1024 JPEG base color is shared by both unlit materials. The scarf and pom are neutral for runtime tinting. The UVs use about 78% of the image.
- Three loose shells after welding UV seams within each mesh. One in `body` and two in `team`. The body continues up the embroidered keeper at the nape. The scarf and pom form the two team pieces. The shared borders use identical positions and weights. Welding both meshes together gives one closed shell with no internal caps.
- The skull reaches 1.20 m. The ears reach 1.378 m. Blender faces −Y and the GLB uses Y up.
- No intersecting triangles at rest. The largest estimated overlap in 876 sampled frames was 18.5 mm in `sad-2` at sample 63 (counting from zero). The vertex checks can miss contacts between vertices or frames.
- The shoulders still pinch during the fastest throw, and the feet lose a little volume in high kicks.

## Rig comparison

Re-read both GLBs. All 42 bone names, the rest transforms, hierarchy and inverse binds match. All 21 action names and durations match. Every sampled channel and value is identical at 30 fps.

| Action | Reference (s) | Mouse (s) | Samples |
|---|---:|---:|---:|
| idle | 2.400 | 2.400 | 73 |
| walk | 0.800 | 0.800 | 25 |
| run | 0.500 | 0.500 | 16 |
| knead | 1.200 | 1.200 | 37 |
| carry | 2.000 | 2.000 | 61 |
| carry-run | 0.500 | 0.500 | 16 |
| aim | 1.000 | 1.000 | 31 |
| throw | 0.700 | 0.700 | 22 |
| throw-big | 1.300 | 1.300 | 40 |
| hit | 0.500 | 0.500 | 16 |
| fall-back | 1.100 | 1.100 | 34 |
| fall-front | 1.100 | 1.100 | 34 |
| up | 1.000 | 1.000 | 31 |
| up-front | 1.000 | 1.000 | 31 |
| dizzy | 2.000 | 2.000 | 61 |
| dodge | 0.600 | 0.600 | 19 |
| slide | 1.000 | 1.000 | 31 |
| glad | 2.400 | 2.400 | 73 |
| glad-2 | 2.000 | 2.000 | 61 |
| sad | 2.800 | 2.800 | 85 |
| sad-2 | 2.600 | 2.600 | 79 |

Matching bones are `root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `brow.L`, `lid.L`, `ear1.L`, `ear2.L`, `brow.R`, `lid.R`, `ear1.R`, `ear2.R`, `shoulder.L`, `arm1.L`, `arm2.L`, `hand.L`, `fingers.L`, `thumb.L`, `shoulder.R`, `arm1.R`, `arm2.R`, `hand.R`, `fingers.R`, `thumb.R`, `hold.R`, `leg1.L`, `leg2.L`, `foot.L`, `toe.L`, `leg1.R`, `leg2.R`, `foot.R`, `toe.R`, `tail1`, `tail2`, `tail3`, `mouth.L`, `mouth.R`, `tongue`.
