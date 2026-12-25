# Sword actions

3,942 triangles in two connected shells. The body has 3,754 triangles and the sword has 188. One embedded 1024 × 1024 JPEG supplies the colour. The static vertex attributes, indices, original bind matrices and JPEG match the accepted GLB.

14 one-shot actions at 30 fps. Every action keys all 32 bones with linear interpolation. The root stays fixed. The four unweighted cloth bones follow the chest or hips with 2–4 frames of lag and a clearance constraint.

## Export checks

Measured after glTF interpolation at every key, whole frame and key midpoint. **Plant** is the largest displacement over a planted interval, with game travel added. It tracks the sole pivot during heel lift. **Slip** is the largest horizontal shift of the same sole vertex within 15 mm of the ground on successive keys or whole frames, including contact transitions. **Floor** is the deepest penetration of any body or sword vertex. **Turn** is the largest parent-relative rotation between consecutive whole frames, including the fractional last frame.

| Action | Seconds | Keys per bone | Plant mm | Slip mm | Floor mm | Knee ° | Elbow ° | Turn ° |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| roll-light | 0.55 | 107 | 0.70 | 2.33 | 1.32 | 26.1–114.4 | 4.4–136.4 | 83.7 |
| roll | 0.62 | 116 | 0.76 | 2.48 | 0.89 | 41.7–116.2 | 4.4–134.6 | 71.6 |
| roll-heavy | 0.78 | 140 | 0.73 | 1.60 | 1.58 | 30.2–132.4 | 4.4–135.1 | 83.4 |
| backstep | 0.46 | 82 | 0.63 | 7.52 | 0.62 | 27.8–98.4 | 43.3–141.3 | 37.4 |
| hurt | 0.50 | 35 | 0.96 | 0.00 | 0.62 | 31.3–75.1 | 39.7–128.8 | 33.3 |
| hurt-big | 0.90 | 114 | 0.31 | 8.14 | 0.24 | 48.1–139.1 | 4.4–128.3 | 52.9 |
| down | 1.10 | 73 | 0.46 | 8.76 | 0.41 | 24.6–100.8 | 4.4–121.7 | 48.3 |
| rise | 0.80 | 99 | 0.14 | 3.18 | 1.45 | 32.8–148.5 | 18.5–122.0 | 35.0 |
| guard-hit | 0.35 | 24 | 1.03 | 0.00 | 0.89 | 54.9–92.4 | 44.0–143.8 | 44.9 |
| guard-broken | 1.60 | 116 | 3.74 | 0.77 | 0.24 | 20.7–83.8 | 4.4–136.6 | 51.3 |
| parry | 0.62 | 76 | 0.26 | 0.00 | 0.25 | 43.9–76.1 | 4.4–148.5 | 48.7 |
| bounce | 0.62 | 78 | 0.31 | 0.00 | 0.29 | 45.4–85.0 | 4.4–133.0 | 46.1 |
| drink | 1.10 | 68 | 0.17 | 0.00 | 0.17 | 42.5–68.1 | 4.4–140.1 | 56.4 |
| die | 2.60 | 157 | 1.13 | 1.19 | 0.11 | 33.5–128.7 | 4.4–121.7 | 22.9 |

The three rolls use uniform forward travel of 4.2, 3.6 and 2.6 m respectively. Backstep uses 1.7 m backward through 0.30 s. All other checks use zero travel.

Ready boundaries match the reference first pose to less than 0.001 mm. Both guard starts match the guard-hit finish. Down ends exactly where rise starts. Die ends suspended, with a 0.502 m pelvis lift from the collapse. There are no repeating clips or velocity seams to match.

Mesh intersection tests found no blade strikes on the body. Rays along the cloth bones cleared the torso and legs at all sampled times. The heavy roll takes the forearm at frame 6. In down, the hip and upper back reach within 3 mm of the floor at frame 12.

## Art review

Three passes of 12 samples per clip from the side, front and rear three-quarter view. I revised the heavy roll support, separated the thighs and hands in the tuck, and corrected the turning sword and the final wrist angle. The heavy roll still comes up quickly after its two-frame pause. The rigid fist shape makes the release in die subtle.

Rebuild with `node blender.mjs make.py`. The editable actions are saved in `tmp/motion.blend`. The sheet is an unlit projection of the exported skin.
