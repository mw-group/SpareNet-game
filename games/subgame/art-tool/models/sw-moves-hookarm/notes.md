# Hook arm | Motion checks

Blender 5.1 at 30 fps. The ten actions key all 28 bones with linear interpolation. The original mesh, skin, bind matrices, node transforms and embedded image match the supplied file. The animation set excludes idle and walk.

3,996 triangles in two meshes. One 1024 × 1024 JPEG. The 7 connected shells comprise 5 in body and 2 in arm after UV splits are joined within each mesh. The shared sleeve seam remains as supplied.

## Playback

The checks reconstruct local transforms and skinning from the GLB at every frame, every quarter frame and all additional keys. Slip measures the horizontal range of toe and heel during each plant, including 0.90 m of travel in rake and 0.60 m in rake2. Floor depth uses the lowest skinned vertex. Bend is elbow and knee flexion from straight.

| Action | Seconds | Slip (mm) | Below floor (mm) | Bend (°) | Peak tip time (s) | Speed (m/s) |
|---|---:|---:|---:|---:|---:|---:|
| cast | 2.20 | 1.71 | 1.04 | 0.0–94.0 | 0.9661 | 71.02 |
| reap | 1.70 | 0.36 | 0.46 | 0.0–91.4 | 0.6542 | 61.39 |
| rake | 1.00 | 0.87 | 0.76 | 5.0–85.5 | 0.5958 | 50.88 |
| rake2 | 1.50 | 0.86 | 0.52 | 0.0–86.0 | 0.4958 | 43.84 |
| hurt | 0.60 | 1.24 | 1.48 | 16.8–87.0 | — | — |
| open | 2.20 | 0.62 | 0.67 | 7.4–111.5 | — | — |
| killed | 1.60 | 0.05 | 4.79 | 0.0–116.8 | — | — |
| rise | 1.10 | 0.65 | 7.20 | 11.0–117.7 | — | — |
| die | 2.60 | 0.25 | 0.74 | 3.0–112.3 | — | — |
| notice | 0.90 | 0.21 | 0.13 | 0.0–111.0 | — | — |

Peak times are midpoints of the fastest sampled intervals at the sharp tip. All four fall inside HIT. The cast hook joint reaches 1.600, 7.400 and 2.500 m at 0.95, 1.18 and 1.32 s, then returns to the cuff at 1.45 s. The flight height is 1.43 m. The reap point sticks 1.700 m forward.

Between 0.95 and 1.32 s the lateral range was 0.08 mm and height range was 0.03 mm, sampled at 0.025-frame intervals. At release and return the largest measured offset between the cord end and the hook socket was 0.07 mm, including key midpoints.

Root displacement was zero. Signed knee and elbow checks found no reversed bends. The supplied triangle overlap test found no limb crossing the torso and no other nonadjacent intersections at the tested times.

The largest joint position mismatch across idle endpoints and the cast → reap, rake → rake2, open → killed and killed → rise transitions was 0.00019 mm. Cast, rake, hurt and notice close at idle with zero speed on both sides. Die holds its final pose. The other clips are one-way transitions.

## Art review

I reviewed front, side and elevated strips and the four warning silhouettes. The apron still looks stiff over the raised knee in open. The cast is easiest to judge in profile because the line foreshortens head-on.
