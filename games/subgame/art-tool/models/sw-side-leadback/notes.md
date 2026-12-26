# Lead carrier · lateral steps

Only `walk-left` (+X) and `walk-right` (−X). The game supplies 0.85 m/s throughout, or 1.275 m in 1.50 s. Both loops run for 45 frames at 30 fps. The 27 bones have linear keys at quarter frames. The root keeps its bind rotation and zero translation.

**Accepted skin** — 4,200 triangles (3,166 body, 1,034 load), four closed shells after joining matching seams, one embedded 1024 × 1024 JPEG. The nearest UV islands are 9.02 px apart. The first 639,512 binary bytes, including skin weights, inverse binds and texture, match the source exactly. All nodes and rest transforms match.

## Decoded GLB checks

I sampled all vertices at 240 Hz, including both endpoints. Slip is the largest 3D sole displacement from the footprint after adding game travel across the loop boundary. The contact bars on the sheet show when each foot is planted.

| Measurement | walk-left | walk-right |
| --- | --- | --- |
| L planted, frames | 0–0.5 and 21.75–45 | 0–23.75 and 43.5–45 |
| R planted, frames | 0–23.25 and 43.75–45 | 0–1 and 21.5–45 |
| Worst slip L / R, mm | 0.061 / 0.017 | 0.031 / 0.038 |
| Minimum lateral foot gap, mm | 20.1 | 20.4 |
| Lowest surface, mm | -0.039 | -0.040 |
| Knee flexion | 32.2°–110.5° | 23.5°–106.4° |
| Elbow flexion | 40.1°–89.6° | 39.2°–94.1° |
| Load roll | -4.9° to +13.1° | -12.7° to +4.9° |
| Loop position error, mm | 0.000 | 0.000 |
| Loop velocity error, mm/s | 0.049 | 0.027 |
| Lowest point in 0.16 s idle blend, mm | -13.1 | -12.3 |

Neither loop has an airborne interval, a reversed knee or elbow, or any intersections between nonadjacent triangles. The smallest alignment with the projected rest bend direction was 0.831 for knees and 0.996 for elbows. Head yaw stayed within 0.001° of forward.

The seam check compares incoming and outgoing vertex velocities 10 microseconds either side of the join. Blender reimported both clips with less than 0.002 mm joint error across all whole frames. There are no attacks, held warnings or strike peaks. The silhouettes show moving poses.

**Compromise** — He gathers his feet closer than in idle. The ankles move up to 252 mm in the change of stance. In a linear crossfade from the first idle pose into the running clips the soles dip up to 13.1 mm.

Rebuild with `node blender.mjs make.py`. The [left](../tmp/final-walk-left.png) and [right](../tmp/final-walk-right.png) proofs show 12 moments from the front, the side and above the 1.8 m hero at 2.5 m.
