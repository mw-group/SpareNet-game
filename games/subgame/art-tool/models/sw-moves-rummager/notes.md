# Rummager motions

1,496 triangles in 7 closed shells. The body is one connected shell, the bundle has four, and lead and rags have one each. One embedded 512 × 512 JPEG. The first 247,588 binary bytes match the reference, including geometry, skinning, inverse binds and image. Scene nodes, rest transforms and materials also match.

Blender 5.1 reimported ten actions at 30 fps. Every action keys all 20 bones with linear interpolation. Root translation stays zero. All idle joins, open → killed → rise and both ends of run match. Run closes at 0 mm with a maximum bone-origin velocity difference of 0.56 mm/s across the seam.

The nine other actions match the accepted animation data byte for byte. The 1.50 s throw also matches through 0.30 s and from 0.80 s onward.

## Throw seen from behind

The pickup ends at 0.30 s. Both heels rise as the load slides down the back. The inspection holds from 0.38 to 0.55 s. A quick dip sets up the backward release at 0.620 s. The game supplies the object and the 0.85–0.95 s hit.

Heights in metres above the floor come from the exported animation. Grip is the contact point near the fingers, wrist is the hand bone origin, and top is the highest deformed vertex of the entire bundle, including the utensils. The last column uses the lower wrist.

| Time (s) | Grip L | Grip R | Wrist L | Wrist R | Top | Wrist clearance |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.38 | 1.496 | 1.496 | 1.329 | 1.329 | 0.981 | 0.348 |
| 0.45 | 1.492 | 1.492 | 1.325 | 1.325 | 0.961 | 0.363 |
| 0.55 | 1.494 | 1.494 | 1.327 | 1.327 | 0.965 | 0.362 |
| 0.62 | 1.485 | 1.485 | 1.319 | 1.319 | 0.947 | 0.371 |

Over 205 samples of the hold, minimum clearance was **0.515 m at the grips** and **0.348 m at the wrists**. The grip midpoint stayed within 1 mm of centre. The hands were at most 0.248 m apart at the grips and moved less than 9 mm each. Knee bend stayed under 6° with no arm stretch.

At 1.80 m eye height, the smaller projected wrist clearance measured 0.419, 0.389 and 0.376 m from 3, 5 and 7 m behind, measured in the image plane through the aim point. The sheet uses a fixed camera 5 m back. The 0.20 m grey ball appears only in the proof. Its flight illustrates a 5 m throw to the middle of the hit window.

The grip midpoint peaked at 31.2 m/s at 0.6196 s, sampled at 1,200 Hz. At release it moved 30.9 m/s back and 1.3 m/s up. During the lift and release the ball cleared the face and hood by at least 32 mm.

## Playback checks

The table gives maxima from the exported GLB. Floor depth includes hidden meshes. I checked all keys and half frames (1,274 poses) for floor depth and joint direction. Neither elbow nor knee reversed against its IK pole. Triangle tests found no crossings between the coat and the forearms, hands, lower legs or feet.

| Motion | Seconds | Slip mm | Below floor mm | Elbow ° | Knee ° |
| --- | ---: | ---: | ---: | ---: | ---: |
| notice | 0.60 | 0.88 | 0.50 | 114.8 | 94.1 |
| throw | 1.50 | 0.26 | 0.05 | 116.0 | 122.4 |
| run | 0.50 | 0.00 | 0.00 | 96.1 | 109.8 |
| swing | 1.60 | 3.15 | 1.17 | 151.0 | 146.1 |
| scatter | 3.00 | 5.57 | 6.07 | 107.2 | 133.6 |
| hurt | 0.40 | 3.04 | 2.25 | 116.9 | 117.7 |
| open | 2.20 | 2.80 | 1.06 | 139.1 | 105.4 |
| killed | 1.60 | — | 0.00 | 122.3 | 92.6 |
| rise | 0.80 | 1.11 | 0.02 | 125.6 | 124.1 |
| die | 2.20 | 3.51 | 0.14 | 105.2 | 126.1 |

Slip bounds the travel of each planted sole vertex at eight samples per frame. In throw the front toe stays planted from frames 7 to 21 while the heel lifts from 9 to 20.92. Run includes 5 m/s of forward travel. The left foot plants at frame −0.25 through 3 across the wrap and the right at 7.25 through 10.5. In killed both feet are airborne.

## Combat timing

- **Swing** holds low from 0.28 to 0.55 s. The bundle centre peaks at 23.2 m/s at 0.732 s inside the 0.62–0.84 s hit. The outer cloth reaches 1.70 m forward.
- **Scatter** uses rags until the 2.60 s retie. **Killed** reacts to the external thrust at 0.60 s and withdrawal at 1.05 s.

## What still shows

From behind, the bundle still hides the ground pickup. The lift takes just 2.4 frames. In the unchanged run and final hug, rigid fingers and cuffs clip the sheet.
