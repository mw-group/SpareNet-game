# Sword motion set

3,942 triangles (3,754 body, 188 sword). 2 connected shells after welding UV splits, one per object. One 1024 × 1024 base-color JPEG. The original mesh data, weights, UVs, JPEG and 28 inverse binds are unchanged. Four unweighted cloth bones use zero edit roll and 2.15–3.9 frames of follow-through.

## Export checks

Blender 5.1 reimported 10 actions and 32 joints. Every joint has linear rotation keys at 30 fps with subframe sampling. Root displacement stays at zero. Checks cover each baked sample and the midpoint to its neighbor. Turns compare local rotations one frame apart. The floor test skins every vertex, including the sword.

| Action | Seconds | Keys per joint | Slip mm | Below floor mm | Knee ° | Elbow ° | Max turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| toss | 0.72 | 65 | 0.45 | 0.25 | 39.5–76.6 | 59.9–148.5 | 52.2 |
| climb | 0.90 | 57 | 2.40 | 0.00 | 28.9–117.6 | 67.8–135.1 | 25.4 |
| climb-off | 0.80 | 85 | 0.70 | 0.27 | 38.6–134.4 | 21.9–129.4 | 52.0 |
| clang | 0.58 | 56 | 0.34 | 0.29 | 42.5–77.3 | 60.9–148.5 | 32.8 |
| caught | 1.20 | 75 | — | 0.00 | 35.7–100.3 | 35.6–74.1 | 20.3 |
| dragged | 0.80 | 87 | 2.55 | 2.35 | 38.5–125.8 | 25.0–141.1 | 51.2 |
| take | 0.90 | 89 | 0.46 | 0.40 | 48.8–114.2 | 35.7–124.0 | 47.9 |
| push | 1.80 | 137 | 3.57 | 3.33 | 50.3–94.3 | 72.7–143.2 | 42.1 |
| sit-down | 1.40 | 85 | 0.16 | 1.49 | 36.6–124.8 | 20.2–148.5 | 38.0 |
| wake | 2.60 | 229 | 2.48 | 5.37 | 18.8–135.2 | 4.4–145.4 | 52.4 |

Slip is the largest 3D separation of a planted marker over its hold, with game motion added. Markers follow the ankle, ball, heel or rung as appropriate. Dragged has two brief heel catches between airborne phases. Caught has no ground contact. All signed knee and elbow bends stay positive. Triangle tests found no blade/body crossings. Cloth centerlines cleared the body.

Climb closes within 0.0000 mm and 0.0000°. Peak joint velocity mismatch is 0.00005 m/s. Caught closes within 0.0000 mm and 0.0000°. Peak joint velocity mismatch is 0.00011 m/s.

Ready boundaries match the reference within 0.0000 mm and 0.0000°. Climb-off starts within 0.0000 mm of climb. I followed the specified transitions where they differ from ready. Climb and caught loop, clang opens at impact, wake starts suspended, and sit-down starts in ready, relaxes and ends kneeling. There was no separate idle clip.

At 0.30 s the toss grip is 0.642 m forward and 1.590 m high. The push grips stay within 0.68 mm of the door targets over frames 10–45. The resting sword tip is 1.0 mm above the ground.

## Art review

Reviewed 12 poses per action from the side, front and rear three-quarter views in three passes, then checked close views in Blender. I revised the wake roll and knee support first, then the rung grips, heel catches, wrist angles and sword arcs. The tightest compromise is the kneeling grip. The right fist stays on the fixed handle just below the pommel, with the left closed over it. The pickup and door press use the original closed fists. A little shoulder compression is still visible in the wake roll.

## Rebuild

Run `python3 make.py` to invoke `node blender.mjs make.py` for the rig, actions, GLB and checks, followed by `python3 sheet.py` for the unlit contact sheet. The three-angle strips can be regenerated with `python3 review.py review out/sw-moves-more.glb`.
