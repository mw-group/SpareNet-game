# Rummager motions

1,496 triangles in 7 closed shells. The body is one connected shell, the bundle has four, and lead and rags have one each. One embedded 512 × 512 JPEG. The first 247,588 binary bytes match the reference, including geometry, skinning, inverse binds and image. Scene nodes, rest transforms and materials also match.

Blender 5.1 reimported ten actions at 30 fps. Every action keys all 20 bones with linear interpolation. Root translation stays zero. All idle joins, open → killed → rise and both ends of run match. Run closes at 0 mm with a maximum bone-origin velocity difference of 0.56 mm/s across the seam.

## Playback checks

The table gives maxima from the exported GLB. Floor depth includes hidden meshes. I checked all keys and half frames (1,121 poses) for floor depth and joint direction. Neither elbow nor knee reversed against its IK pole. Triangle tests found no crossings between the coat and the forearms, hands, lower legs or feet.

| Motion | Seconds | Slip mm | Below floor mm | Elbow ° | Knee ° |
| --- | ---: | ---: | ---: | ---: | ---: |
| notice | 0.60 | 0.88 | 0.50 | 114.8 | 94.1 |
| throw | 1.50 | 0.64 | 0.05 | 116.0 | 122.4 |
| run | 0.50 | 0.00 | 0.00 | 96.1 | 109.8 |
| swing | 1.60 | 3.15 | 1.17 | 151.0 | 146.1 |
| scatter | 3.00 | 5.57 | 6.07 | 107.2 | 133.6 |
| hurt | 0.40 | 3.04 | 2.25 | 116.9 | 117.7 |
| open | 2.20 | 2.80 | 1.06 | 139.1 | 105.4 |
| killed | 1.60 | — | 0.00 | 122.3 | 92.6 |
| rise | 0.80 | 1.11 | 0.02 | 125.6 | 124.1 |
| die | 2.20 | 3.51 | 0.14 | 105.2 | 126.1 |

Slip bounds the travel of each sole vertex during planted intervals, sampled eight times per frame. Run includes 5 m/s of forward travel. The left foot plants at frame −0.25 through 3 across the wrap and the right at 7.25 through 10.5. In killed both feet are airborne.

## Combat timing

- **Throw** picks up at 0.30 s and inspects at 0.45 s. The last two frames of the inspection lift the hands to release at 0.620 s, 1.22 m above ground, moving backwards. The midpoint between the hands peaks at 19.4 m/s at 0.622 s. The game supplies the projectile and its 0.85–0.95 s hit.
- **Swing** holds low from 0.28 to 0.55 s. The bundle centre peaks at 23.2 m/s at 0.732 s inside the 0.62–0.84 s hit. The outer cloth reaches 1.70 m forward.
- **Scatter** uses rags until the 2.60 s retie. **Killed** reacts to the external thrust at 0.60 s and withdrawal at 1.05 s.

## What still shows

The rigid fingers and cuffs clip the sheet in close grips, especially during the run and final hug. The coat stretches between widely separated knees. The rear view still hides part of the throw inspection.
