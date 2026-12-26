# The Shut-in · motion check

2,790 triangles · one 1024 × 1024 JPEG · 8 connected shells (1 body, 7 cabinet and fittings).

All 22 joints keyed in every clip. The mesh, weights, UVs, texture and inverse bind bytes match the source. Nodes, material and rest transforms are unchanged. Only the twelve new actions are in the GLB.

## Catch clearance

Only `gulp` and `gulp-hold` changed. The ten retained actions match the previous export key for key. The existing channels in `gulp` match through 1.15 s, with the new shoulder translations held at their original local values until the flash ends. `gulp-hold` joins `gulp` at 1.32 and 2.30 s.

The player stands 0.95 m along glTF +Z. Distances below use the final skinned vertices relative to the root, including both endpoints, every frame and every 1/16 frame. The face and gown UV islands include the hair, neck and breast. The last column also counts every sleeve vertex with any torso weight.

| Action | Interval (s) | Head and hair (m) | Neck, breast and gown (m) | Including blended sleeve seams (m) |
|---|---|---:|---:|---:|
| gulp | 1.32–2.30 | 0.46964 | 0.46379 | 0.48854 |
| gulp-hold | 0.00–1.10 | 0.46964 | 0.46404 | 0.49026 |

The clasp is measured where the two hands cross the player’s vertical centre plane. Finger overlap is measured from the front. Elbow spacing is lateral. The last column tests the arm triangles against a full 0.50 m diameter cylinder throughout the longer intervals above, including release. It measures the smallest gap to the cylinder surface.

| Action | Clasp (s) | Crossed hands +Z (m) | Height (m) | Min overlap (mm) | Min elbows (m) | Gap (mm) |
|---|---|---:|---:|---:|---:|---:|
| gulp | 1.32–1.60 | 1.211–1.295 | 1.211–1.383 | 80 | 0.807 | 7.3 |
| gulp-hold | 0.00–0.70 | 1.208–1.295 | 1.218–1.388 | 80 | 0.807 | 5.5 |

Head, gown and both hands reach their furthest points at 1.210 s (checked every 0.01 frame during the hit). The two middle-finger markers average 2.302 m forward and 1.482 m high. The head passes through the player’s position during the requested flash. Its leading edge reaches 1.603 m and snaps back by 1.320 s.

Both grabs use the original skeleton. The shoulders slide forward under the sleeves as the spine lowers. The IK links retain their lengths. The grey figure and the see-through views of the case appear only in the sheet.

## Playback at 30 fps

The tests read the finished GLB with linear translation and scale and shortest-arc quaternion interpolation. Floor and bend checks sample quarter frames. Slip is the maximum displacement from planting of any supporting sole vertex, or the supporting toe or heel on a pivot. It includes the game’s two forward moves. Negative floor values are below ground.

| Clip | Frames | Slip (mm) | Lowest (mm) | Elbow flexion | Knee flexion |
|---|---:|---:|---:|---:|---:|
| notice | 27 | 0.47 | -0.41 | 44.6–154.1° | 65.1–110.1° |
| gulp | 78 | 1.09 | -1.06 | 0.5–153.2° | 0.7–121.3° |
| gulp-hold | 33 | 0.02 | -0.02 | 0.5–50.8° | 108.3–121.4° |
| slam | 45 | 0.58 | -0.53 | 44.6–156.0° | 49.1–113.2° |
| tip | 93 | 0.53 | -1.81 | 0.5–154.1° | 55.7–114.4° |
| fall | 120 | 0.36 | -2.88 | 0.5–153.2° | 16.8–107.9° |
| whirl | 57 | 0.42 | -0.24 | 44.6–152.7° | 75.9–119.1° |
| hurt | 15 | 1.16 | -1.00 | 44.6–154.9° | 79.7–110.4° |
| open | 66 | 0.10 | -0.32 | 0.5–149.9° | 32.8–115.5° |
| killed | 48 | 0.00 | -0.32 | 10.0–137.0° | 63.3–69.0° |
| rise | 33 | 0.11 | -2.72 | 44.6–154.2° | 45.9–103.6° |
| die | 90 | 0.02 | -0.01 | 44.6–154.1° | 0.9–108.3° |

Root translation stayed at zero. Maximum mesh error at graph joins was 0.0001 mm. Both ends of each idle-to-idle action have flat tangents (0.000 mm/s at the seam). No cyclic locomotion was added.

Knees use a forward pole in the hip frame. Elbows bend down or out in the case frame. The checks found 0 reversed bends and 0 limb segments crossing the torso away from the sockets. Blender triangle tests on all integer frames found 0 forearm, hand, shin or foot intersections with the spine, chest, neck or head. The test excludes folds where the sleeve or stocking joins the body.

## Strike timing

Peak speed uses an eighth-frame interval in world space with game travel applied. The full-frame peaks also fall inside the specified windows.

| Clip | Tracked point | Hit (s) | Peak (s) | m/s |
|---|---|---:|---:|---:|
| gulp | middle finger L | 1.15–1.32 | 1.202 | 59.2 |
| gulp | middle finger R | 1.15–1.32 | 1.198 | 62.1 |
| slam | right free corner | 0.62–0.78 | 0.652 | 61.6 |
| tip | top front edge | 1.30–1.42 | 1.310 | 36.3 |
| fall | top front edge | 0.65–0.75 | 0.677 | 31.1 |
| whirl | upper door corner L | 0.75–1.00 | 0.852 | 40.5 |
| whirl | upper door corner R | 0.75–1.00 | 0.856 | 47.4 |

The slap reaches 2.20 m. The tipping crown reaches 2.40 m. These distances are relative to the moving root.

## Art review

I reviewed three rounds of front, profile and overhead strips plus black warning silhouettes. The high camera looks over the position of a 1.8 m player at 2.5 m. The new passes corrected the sleeve path past the jamb, staggered the palms and adjusted the elbow paths around the player.

The cuff and stockings still crease at tight bends. The door lip brushes the fingers during closure and the coats occasionally clip the lining.

Rebuild with `node blender.mjs make.py`. The local curve helper fills in the missing import in the reference controller. I took the wait and idle boundary keys from the source file.
