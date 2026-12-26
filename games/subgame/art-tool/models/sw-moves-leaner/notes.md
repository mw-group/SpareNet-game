# The Leaner · motion set

2,988 triangles · 1024 × 1024 JPEG · 1 connected shell after welding UV splits · 0 loose pieces.

The mesh, normals, UVs, weights, bind matrices and JPEG match the source byte for byte. The node hierarchy, rest transforms and material are unchanged. Only these ten actions ship. Each keys all 25 joints at 30 fps with linear interpolation and a stationary root.

## Playback checks

I sampled the exported skin at every key and every quarter frame (2,332 poses). Slip is the greatest 3D displacement of any fully foot/toe-weighted vertex from the start of a plant, including game travel. The deliberate rear slide, foot rolls and airborne swings are outside those locks.

| Motion | Seconds | Worst slip, mm | Lowest point, mm | Peak during HIT |
|---|---:|---:|---:|---|
| notice | 0.80 | 1.29 | -1.06 |  |
| lean | 4.30 | 7.48 | -6.90 | 1.121 s · 8.90 m/s |
| slump | 2.80 | 3.07 | -4.12 |  |
| press | 1.70 | 5.71 | -4.81 | 0.704 s · 15.35 m/s |
| turn | 1.80 | 0.92 | -0.62 | 0.696 s · 39.06 m/s |
| hurt | 0.45 | 0.24 | -0.40 |  |
| open | 2.20 | 0.20 | -3.21 |  |
| killed | 1.60 | 0.67 | -3.43 |  |
| rise | 1.00 | 1.95 | -3.17 |  |
| die | 2.60 | 0.36 | -8.41 |  |

Peak speed follows the front of the right shoulder for lean and press, and the left fingers for turn. Times are sample midpoints. Lean covers exactly 9 m from 1.05 to 2.70 s (5.455 m/s). Press covers 0.8 m from 0.50 to 0.80 s.

- Knees flexed 19.8°–128.1° and elbows 0.7°–128.1°. No bend reversed relative to the keyed IK plane.
- No limb crossed the torso in the triangle tests. These exclude joint folds with rest triangle centres within 115 mm and faces sharing a vertex.
- The five idle-to-idle clips close within 0.001 mm with zero seam speed. Slump matches lean at 1.60 s. Open, killed and rise join within 0.01 mm. Die holds its final pose.

## What still bothers me

The eyes are painted shut. The head movement in notice suggests a glance, but there is no literal blink. The shared finger controls also leave a slight hook to the open hand in turn.

## Rebuild

Run `node blender.mjs make.py` followed by `python3 -B finish.py`. The supplied motion script imports a missing `refs.rig` module. The local `rig.py` supplies its math helpers. The first idle pose comes directly from the reference GLB. Camera strips are in `tmp/<motion>.jpg`, ordered front, right and above the hero.
