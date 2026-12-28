# Unweigher   /   Great sword

3,754 triangles · 1 connected shell · 1024 × 1024 JPEG · 32 bones. The skin, bind, UVs and atlas are unchanged. The sword is a review prop only.

| Action | Seconds | Keys per track | Plant drift mm | Grip error mm | Body min mm | Blade min mm | Knee ° | Elbow ° | Peak turn °/frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| unweigher-heavy | 1.50 | 475 | 0.701 | 0.402 | -3.23 | 156.0 | 33.6–101.3 | 16.7–116.8 | 58.1 |
| unweigher-heavy2 | 1.46 | 435 | 0.463 | 0.474 | -4.15 | 105.9 | 16.0–109.5 | 16.7–114.5 | 49.0 |
| unweigher-heavy3 | 2.10 | 550 | 0.464 | 0.120 | -1.67 | 156.0 | 41.7–107.0 | 16.8–110.2 | 46.0 |
| unweigher-draw | 1.60 | 291 | 0.040 | 0.392 | 0.00 | 149.0 | 27.6–62.2 | 58.8–114.1 | 34.7 |

30 fps, linear keys and extra subframes. Drift bounds the full travel of the planted toe contact in game space. Foot and grip checks include midpoints between keys. Floor and intersection checks use the skinned body and the curved prop at every key. Reach uses the 1.54 m grip axis.

| Cut | Hit window s | Front s | Forward m | Entry / front / exit height m | Peak speed at s |
|---|---:|---:|---:|---:|---:|
| 1 | 0.60–0.70 | 0.65 | 3.000 | 2.60 / 1.24 / 0.40 | 0.649 |
| 2 | 0.50–0.60 | 0.55 | 3.100 | 2.68 / 1.16 / 0.15 | 0.549 |
| 3 | 0.62–0.86 | 0.74 | 3.300 | 1.12 / 1.11 / 1.11 | 0.741 |

All four are single plays. Root stays fixed. All finish in great-ready and the first cut and draw also begin there. The first hold is fixed in game space through the start of travel. The sweep’s blade heading runs from 130° left to 150° right.

- 1 → 2 at 0.86 s · 0.000 mm maximum joint gap · 0.002 m/s maximum difference in fist velocity.
- 2 → 3 at 0.84 s · 0.000 mm maximum joint gap · 0.000 m/s maximum difference in fist velocity.

No blade intersections with the skinned body at any baked sample.
The guard clears the arms and only the fists touch the handle.
The forearms and fists clear one another, the torso, head and thighs.
The four cloth bone segments clear the body.
At least one supporting foot throughout.

The two holds drift less than 0.001 mm in game space. There are no looping actions.

## Artist’s note

The first step still reads briskly in profile. The right foot has only five frames to pass the left and take the weight before contact.

Rebuild from the workspace with `node blender.mjs make.py`. The unlit strips use a depth buffer and the embedded color atlas.
