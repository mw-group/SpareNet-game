# The Morning Weigher

13 new actions at 30 fps. The original meshes, skin, node transforms, inverse bind matrices, material and JPEG are unchanged. The two earlier clips are excluded.

- 3,200 triangles across the figure (2,788) and beam assembly (412).
- One unlit 1024 × 1024 JPEG. 13 connected shells after welding UV seams, seven on the figure and six in the beam assembly.
- All 28 joints keyed in each action with linear interpolation. Root translation is zero throughout.

## Playback checks

I sampled the exported GLB 3,117 times, including every frame, quarter frames and the denser keys around the blows. Slip is the greatest displacement of a planted sole from its contact pose, including the toe pivot in round. I added 0.50 m of uniform forward travel from 0.60 to 0.90 s in dip. Floor is the lowest skinned vertex.

| Action | Seconds | Slip (mm) | Floor (mm) | Peak strike time · speed |
|---|---:|---:|---:|---:|
| notice | 0.90 | 0.008 | -0.008 | — |
| weigh | 2.20 | 0.125 | -0.125 | — |
| nod | 1.40 | 0.013 | -0.013 | — |
| bend | 3.40 | 0.262 | -0.936 | — |
| dip | 2.10 | 0.323 | -2.266 | 0.9000 s · 23.07 m/s |
| tail | 2.10 | 0.279 | -0.362 | 0.9000 s · 22.01 m/s |
| round | 2.30 | 0.555 | -0.488 | 0.9042 s · 44.93 m/s |
| kick | 1.40 | 0.230 | -0.229 | 0.6167 s · 43.99 m/s |
| hurt | 0.45 | 1.898 | -1.868 | — |
| open | 2.20 | 0.092 | -2.536 | — |
| killed | 1.60 | 0.000 | -2.536 | — |
| rise | 1.10 | 0.222 | -2.536 | — |
| die | 3.00 | 0.104 | -2.536 | — |

Strike speed uses the incoming distance per sample at the bottom centre of the pan or weight, or the centre of the right sole. All four peaks occur inside the hit windows.

- At 0.90 s the pan lands 2.500 m forward in dip, the weight lands 1.600 m behind in tail, and the pan crosses centre 2.800 m ahead in round. Distances are relative to the moving figure.
- Kick reaches 1.315 m forward at 1.485 m high. The hip turn in round totals 360.000° left.
- At 0.70 s the pan is 2.200 m ahead and 0.100 m clear in weigh. In bend it rests 1.900 m ahead. Maximum swing from vertical across the set is 6.08°.
- Signed flexion stayed positive. Knee flexion ranged from 5.8° to 138.0° and elbow flexion from 10.4° to 78.3°. Blender triangle tests found no limb crossing the trunk at 1,746 baked poses, excluding triangles that share a vertex.
- Return poses and open → killed → rise match within 0.00048 mm. Both ends ease to rest. Motion across either end interval is below 0.001 mm.
- Three review passes covered front, profile, the view above a 1.8 m traveller standing 2.5 m ahead and the warnings in black at 6 m.

## Limits

The fixed face has no eyelid control, so the bowed head carries the half-shut expression. The five back pans settle in three rigged groups. Some cloth folds pinch around the high knee and elbows, and the hook grazes a suspension cord in bend. The sword thrust is acted by the weigher only.

## Rebuild

Run `node blender.mjs make.py render`, then `python3 audit.py`, `python3 notes.py` and `python3 sheet.py`. For the three camera strips run `python3 proof.py review pass3 final`.
