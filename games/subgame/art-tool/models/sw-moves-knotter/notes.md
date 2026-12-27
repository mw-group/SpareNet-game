# The Knotter · motion set

2,794 triangles, 3 closed shells (figure, kerchief knot, ball), one embedded 1024 × 1024 JPEG. The original mesh, weights, UVs, normals, inverse bind matrices and image bytes match the reference. The 34 bones and rest transforms are unchanged. Only the nine new actions are present.

## Playback checks

The GLB was decoded independently at every frame, quarter frames and all additional keys. All channels use linear interpolation at 30 fps. Root translation is zero. No clip has a game travel interval. Slip includes the greatest displacement of a planted sole point and horizontal travel during heel or toe contact. Floor depth is positive downwards.

| Action | Seconds | Samples | Slip (mm) | Floor depth (mm) | Limb–trunk crossings |
|---|---:|---:|---:|---:|---:|
| notice | 0.80 | 97 | 0.02 | 0.00 | 0 |
| noose | 2.20 | 267 | 0.53 | 0.06 | 0 |
| slap | 1.70 | 237 | 0.24 | 0.08 | 0 |
| pulls | 1.20 | 145 | 0.03 | 0.03 | 0 |
| hurt | 0.60 | 73 | 0.38 | 0.03 | 0 |
| open | 2.20 | 265 | 0.07 | 0.08 | 0 |
| killed | 1.60 | 193 | airborne | 0.08 | 0 |
| rise | 1.10 | 133 | 0.37 | 0.11 | 0 |
| die | 3.00 | 361 | 0.61 | 0.17 | 0 |

- Knee angles span 36.7–110.0° and elbows 77.7–169.8°. The largest change of bend plane between samples was 15.6°. No joint reversed. Triangle tests found no intersections between nonadjacent faces at 982 keyed poses and 973 intervening midpoints.
- The pulls loop closes with 0.000 mm position error and 0.000000 m/s velocity error. The open → killed → rise joins match exactly. All other shared endpoints match the first knots pose.
- In noose the load reaches 1.601 m. Peak gripR speed is 28.51 m/s at 1.050 s. Release is keyed at 1.050 s, 0.950 m high. The game supplies the loop.
- In slap the five fingertip centres move fastest as a group at 0.675 s (61.58 m/s). At 0.688 s the middle strand is 1.604 m forward and 0.969 m high. Speeds were sampled at 1,800 Hz.
- Open rests on the ball with the chest joint 0.686 m high. Killed reacts to the external sword from 0.600 s through the draw at 1.050 s. Peak chest response is 0.699 s.

## Art review

I reviewed twelve evenly spaced poses per clip from the front, side and above the hero, plus black warnings at 6 m. The fine finger crossing in die is clearest from above. In profile the three outer strands move together on the shared finger chain.
