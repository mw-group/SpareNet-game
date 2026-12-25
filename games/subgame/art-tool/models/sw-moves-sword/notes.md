# Sword motions

3,942 triangles (3,754 body, 188 sword). One 1024 × 1024 JPEG. 2 loose shells after welding UV splits, one per mesh. Compared the mesh buffers, texture and 28 original bind matrices byte for byte with the accepted GLB. The four unweighted cloth bones bring the total to 32.

## Playback checks

2,866 poses from the exported GLB, including every key and every midpoint. The root stays at zero. Slip tracks the front sole through toe roll and the ankle during flat support, after adding the specified game travel. Below measures the deepest body or sword vertex. Bends are signed. The final columns give the largest local rotation over one frame outside a blow and over the full clip.

No blade intersections or cloth centreline crossings with the body were detected. The maximum error in the second hand’s grip during two-handed holds was 0.56 mm.

| Action | s | Keys per bone | Slip mm | Below mm | Knee ° | Elbow ° | Outside ° | All ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| light1 | 0.86 | 109 | 1.50 | 0.06 | 44.3–74.6 | 24.4–125.7 | 49.9 | 55.0 |
| light2 | 0.84 | 106 | 0.54 | 0.12 | 51.3–108.0 | 19.7–138.0 | 36.8 | 44.3 |
| light3 | 1.08 | 132 | 1.59 | 0.15 | 3.5–98.4 | 16.9–140.0 | 52.5 | 52.5 |
| heavy | 1.30 | 162 | 3.81 | 0.38 | 19.2–98.9 | 21.9–141.8 | 49.0 | 88.4 |
| run-hit | 0.98 | 121 | 4.05 | 0.22 | 19.1–119.2 | 29.9–135.5 | 48.5 | 55.8 |
| roll-hit | 0.78 | 96 | 0.25 | 0.71 | 46.0–122.7 | 31.5–122.1 | 36.9 | 52.7 |
| fall-hit | 0.90 | 110 | 2.76 | 0.82 | 50.0–123.5 | 48.7–125.1 | 50.3 | 50.3 |
| fall | 0.60 | 39 | 0.00 | 0.00 | 70.3–115.9 | 22.7–96.7 | 10.7 | 10.7 |
| land | 0.70 | 43 | 2.17 | 1.57 | 40.2–130.9 | 31.8–121.7 | 40.3 | 40.3 |
| kill | 1.60 | 205 | 2.23 | 0.14 | 24.4–92.2 | 18.4–121.7 | 55.5 | 76.0 |
| backstab | 1.50 | 193 | 2.23 | 0.11 | 33.8–87.3 | 24.0–137.7 | 52.8 | 55.4 |
| rest | 4.00 | 123 | 0.00 | 0.00 | 98.5–123.7 | 89.7–101.3 | 0.4 | 0.4 |

Fall closes at 0.0000 mm with a maximum joint velocity mismatch of 0.00003 m/s and 0.00009 rad/s. Rest closes at 0.0000 mm with a maximum joint velocity mismatch of 0.00003 m/s and 0.00008 rad/s.

## Timing

All ten single actions end in the accepted ready pose. The actions `light1`, `heavy`, `kill` and `backstab` also start there. Both combo entries match the preceding 0.50 s pose on every channel. The actions `run-hit`, `roll-hit`, `fall-hit` and `land` use their specified entry poses. Fall and rest are independent loops.

The first cut travels from 75° right to 65° left, at about 1.31 m. Both finishing thrusts reach 1.10 m within 1 mm at contact. The upward thrust holds for 0.25 s after extension.

Measured times of peak tip speed in seconds — light1 0.329, light2 0.296, light3 0.446, heavy 0.646, run-hit 0.354, roll-hit 0.254, fall-hit 0.046, kill 0.600, backstab 0.550.

## Art review

I reviewed the side, front and rear three-quarter strips and the blade trails. The long lunge reads best in profile. The backward spring and launch are compressed by the fixed travel times. The front skirt anchor rises with the thigh in deep bends. The control paths are checked, but drape on a dressed character is untested. The two finishers assume a bent opponent at 1.10 m. I used the target distance to check the strikes. The scene contains no opponent.
