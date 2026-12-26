# The Catcher

2,990 triangles · 1 connected shell · 0 loose shells · one embedded 1024 × 1024 JPEG · 32 bones.

The mesh, weights, bind matrices and texture payload match the source byte for byte. The node hierarchy, rest transforms and material are unchanged. The eleven new clips use linear interpolation at 30 fps with extra keys through the fast changes. The root stays fixed.

## Playback checks

Checked 2,551 poses decoded from the GLB, including all frames, quarter frames and extra keys. Peak slip was 7.52 mm. Maximum floor penetration was 7.81 mm. There were 0 reversed bends against the animated IK poles and 0 limb intersections with the trunk or head.

| Clip | Frames | Slip mm | Below floor mm | Elbow ° | Knee ° | Limb hits |
|---|---:|---:|---:|---:|---:|---:|
| notice | 27 | 0.33 | 1.07 | 1.6–86.7 | 24.3–55.2 | 0 |
| listen | 72 | 0.02 | 0.04 | 38.9–120.7 | 33.9–45.3 | 0 |
| catch | 60 | 7.52 | 1.18 | 1.6–86.2 | 13.2–108.9 | 0 |
| missed | 90 | 5.81 | 0.87 | 1.6–118.2 | 31.3–109.7 | 0 |
| crush | 57 | 6.15 | 0.75 | 1.6–122.1 | 31.4–110.1 | 0 |
| sweep | 51 | 1.76 | 1.77 | 1.6–117.0 | 23.8–100.0 | 0 |
| hurt | 15 | 1.19 | 1.01 | 6.9–131.4 | 33.9–92.6 | 0 |
| open | 66 | 2.34 | 0.92 | 38.9–93.6 | 33.9–116.9 | 0 |
| killed | 48 | 0.14 | 4.89 | 21.3–110.9 | 110.4–120.1 | 0 |
| rise | 30 | 0.72 | 1.27 | 38.9–64.1 | 33.9–120.1 | 0 |
| die | 84 | 3.46 | 7.81 | 34.6–142.2 | 32.6–135.5 | 0 |

Slip measures the largest horizontal separation of each boot vertex during continuous contact within 3 mm of the floor. This includes toe pivots and adds 3.6 m of forward travel at 10 m/s from 0.82 to 1.18 s in catch. Both feet are airborne during that interval. Joint angles measure flexion from straight. Limb hits use triangle overlap against the chest, spine, pelvis, neck and head, classified by dominant skin weights.

The listen loop closes within 0.0000 mm and 0.0000 mm/s at the seam. Maximum vertex mismatch across idle and branch joins was 0.0011 mm. Maximum difference from the IK controls on whole frames was 0.0019 mm.

## Strike timing

Speeds track the ends of the finger bones in world space at 240 Hz. Reach and height are measured relative to the root as each hand crosses the centre plane.

| Hand | Peak s | Peak m/s | Crossing s | Forward m | Height m |
|---|---:|---:|---:|---:|---:|
| catch R | 1.081 | 39.2 | 1.082 | 1.90 | 1.18 |
| catch L | 1.098 | 39.3 | 1.098 | 1.90 | 1.47 |
| sweep R | 0.835 | 84.4 | 0.838 | 2.60 | 1.29 |

Catch holds from 0.40 to 0.78 s and hits from 1.00 to 1.22 s. Missed and crush start at its 1.25 s pose. Sweep holds from 0.30 to 0.62 s and hits from 0.72 to 0.98 s. Killed starts at the end of open and rise starts at the end of killed.

## Art review

I reviewed twelve even samples per clip from the front, side and above the hero, plus the warnings in black. The stiffest detail is the hem folding into the shins on deep kneels. The skin also pinches locally at tightly bent elbows and at the nape in missed.
