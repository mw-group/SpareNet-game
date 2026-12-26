# Recarver · motion set

2,772 triangles · 9 connected shells across the five meshes · one embedded 1024 × 1024 JPEG. The original mesh and skin buffers, JPEG, node defaults and inverse binds are unchanged. Only the 12 new clips are present.

## Playback

30 fps with linear keys on all 25 joints. The two 0.45 s clips end at frame 13.5. Root stays at zero. The game supplies the 1.5 m hanging height, switches `rope` to `end` at the start of `drop`, and lowers the figure from 0.05 to 0.40 s. No horizontal game travel is specified. The chisel slides through the right hand while the seated figure braces on it. The attacker and sword stay external.

## Checks on the exported GLB

1,508 samples including every frame, half frames and additional strike keys. Slip is horizontal drift from first contact while the sole is within 9 mm of the floor. I tracked the sole centre or the fixed left toe pivot in peck and die2. Depth includes the tools and active tether. Angles are signed flexion in the upper segment's bend plane. Crossings count samples with triangle intersections against coat or head, excluding the sewn shoulder and hip joins.

| Clip | Seconds | Slip mm | Depth mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|---:|
| notice | 0.80 | — | 0.0 | 66.4–126.5 | 86.0–125.4 | 0 |
| chisel | 2.70 | — | 0.0 | 1.9–138.0 | 26.9–123.6 | 0 |
| cross | 3.70 | — | 0.0 | 1.9–127.3 | 36.2–122.3 | 0 |
| hurt | 0.45 | — | 0.0 | 1.9–131.5 | 35.0–122.6 | 0 |
| drop | 3.00 | 6.7 | 6.1 | 1.9–127.5 | 40.1–137.8 | 0 |
| die | 2.40 | — | 0.0 | 1.9–103.8 | 23.4–122.3 | 0 |
| peck | 2.10 | 10.5 | 4.4 | 1.9–145.0 | 1.8–130.4 | 0 |
| hurt2 | 0.45 | 6.8 | 0.0 | 50.2–118.8 | 48.2–88.7 | 0 |
| open | 2.20 | 9.5 | 2.9 | 25.7–128.8 | 1.8–133.5 | 0 |
| killed | 1.60 | 0.0 | 3.0 | 40.8–107.7 | 70.1–86.1 | 0 |
| rise | 0.90 | 12.7 | 1.8 | 69.4–125.9 | 35.6–139.3 | 0 |
| die2 | 2.40 | 3.3 | 7.1 | 66.3–145.0 | 38.9–143.5 | 0 |

The six returning clips close at rest. Maximum joint transform difference at idle and linked joins is 5.3e-08. Endpoint velocity mismatch is 0.0e+00 per second. Maximum lateral deviation over 6 m of rope is 0.000 mm. Maximum measured displacement of head, chisel point and supporting joints during the holds is 0.000 mm.

## Chisel edge

The speed is measured at the centre of the cutting edge between consecutive keys. Forward distance is measured at the end of each hit window.

| Clip | Hit s | Fastest interval s | m/s | Forward m |
|---|---:|---:|---:|---:|
| chisel | 1.40–1.50 | 1.4500–1.4583 | 16.19 | 2.099 |
| cross | 1.40–1.50 | 1.4083–1.4167 | 29.62 | 2.099 |
| cross | 1.80–1.90 | 1.8583–1.8667 | 10.61 | 1.992 |
| peck | 0.95–1.05 | 1.0083–1.0167 | 20.60 | 2.900 |

## Artist’s note

The second cross strike is clearest at an angle. Straight on, the shaft briefly overlaps the apron. The left fist is sculpted closed, so the wipe reads as a pass of the knuckles.

Rebuild with `node blender.mjs make.py`. The original controls import a missing math module. Local `rig.py` supplies it, with idle poses read directly from the reference. The front, side, player and contact proofs are in `tmp/`.
