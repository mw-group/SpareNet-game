# The Hand-over-Hand · motion checks

The GLB contains the 12 new actions at 30 fps. All 45 bones have linear rotation and position tracks. Extra samples mark the strike and hold boundaries. The 3,200 triangles, two connected shells (one each in `upper` and `lower`), single 1024 × 1024 JPEG, weights and bind data match the supplied file byte for byte. The node hierarchy and rest transforms also match.

## Playback

Both sides of the detachable seam are weighted to `ahands`. For `torn` and `pulled`, add the animated `lower.translation` to the lower shell **after skinning**, in model space, once. A viewer following standard glTF skinning ignores translation on a skinned mesh node, so the two parts stay joined in that viewer. The proof sheet includes this game-side offset. Hide `lower` from frame 33 in `torn`, frame 39 in `pulled`, and throughout `die`. The frame at removal was included in the floor test.

## Readback

Tested 726 samples from the GLB, including all integer frames. The largest vertex difference from the IK bake was 0.0038 mm. Root travel was 0.000 mm. No steps or planted feet occur. The hooks slip 103 mm under the excessive weight in `pulled`.

The greatest gap normal to either A–B contact cap was 0.485 mm before release. B–C and C–D share vertices, so the gap there is zero. The floor is at −8.86 m. Maximum penetration was 0.00 mm.

The largest difference across seven linked poses and all specified `hangs` endpoints was 0.0000 mm. For the four actions returning directly to their own start, the largest difference in one-sided endpoint velocities was 0.00000 m/s. No idle loop is included.

| Action | Seconds | Samples | Lowest clearance (m) | Elbow flexion (°) | Limb–torso or head contacts¹ |
|:---|---:|---:|---:|---:|---:|
| notice | 1.20 | 37 | 1.349 | 32.1–76.3 | 0 |
| reach | 2.90 | 92 | 0.895 | 17.8–70.4 | 0 |
| reach-hold | 2.60 | 79 | 1.005 | 11.7–99.1 | 0 |
| reach-back | 1.80 | 55 | 0.935 | 11.7–102.4 | 0 |
| clap | 2.10 | 69 | 0.847 | 10.3–81.3 | 0 |
| torn | 1.40 | 43 | 0.077 | 18.8–80.4 | 0 |
| pulled | 1.60 | 51 | 0.001 | 7.7–59.6 | 0 |
| hurt | 0.50 | 16 | 1.367 | 32.1–80.4 | 0 |
| open | 2.20 | 67 | 0.500 | 14.9–61.8 | 0 |
| killed | 1.60 | 50 | 0.377 | 14.8–47.7 | 0 |
| rise | 1.10 | 34 | 0.377 | 14.9–79.2 | 0 |
| die | 4.40 | 133 | 6.808 | 22.2–135.6 | 0 |

¹ Number of samples with nonadjacent triangle crossings between limbs and coat or head. Elbow flexion is the change in direction from upper arm to forearm. The solver uses a bend pole and keeps the elbows off the straight line. The shared leg bones provide no separate knee angle.

## Contact timing

Speeds use consecutive exported samples, dated at the end of each interval. The final approach to the reach target is fastest on the interval ending at 1.100 s. The clap peaks during the closing arc and reaches prayer at 0.920 s. Position and spread use the midpoint and separation of the wrist controls.

| Blow | Left peak | Right peak | Contact (Y, Z) | Warning span | Wrist drift during hold |
|:---|---:|---:|---:|---:|---:|
| reach | 17.09 m/s at 1.100 s | 17.09 m/s at 1.100 s | (-7.660, 0.900) m | 1.100 m | 0.001 mm |
| clap | 21.05 m/s at 0.867 s | 21.05 m/s at 0.867 s | (-7.460, 0.900) m | 2.200 m | 0.001 mm |

The reach warning sinks 0.350 m. The lift rises 8.860 m to Y +1.200 m, Z 0.300 m. At 2.50 s the hands are at Y +1.200 m, Z 1.200 m. The folded mass extends 2.20 m below the beam.

The ankle carrier drops 3.400 m in `torn`. In `pulled` the hands sink 0.500 m. In `open` the fingertips end 0.500 m above the floor and the head pivot is at 1.582 m.

## Limits

A has one paired grip and no finger joints. The release is staggered at the elbows and wrists. I would like more separation in the tight turn of the lift and its return. Some cuff, trouser and rag triangles overlap in the coil and falls. Arm length varies under load.

Rebuild with `node blender.mjs make.py`, then `python3 proofing.py` and `python3 verify.py`. The three-view film strips are in `tmp/*-review.jpg`.
