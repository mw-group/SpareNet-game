# The Shut-in · motion check

2,790 triangles · one 1024 × 1024 JPEG · 8 connected shells (1 body, 7 cabinet and fittings).

All 22 joints keyed in every clip. The mesh, weights, UVs, texture and inverse bind bytes match the source. Nodes, material and rest transforms are unchanged. Only the twelve new actions are in the GLB.

## Playback at 30 fps

The tests read the finished GLB with linear translation and scale and shortest-arc quaternion interpolation. Floor and bend checks sample quarter frames. Slip is the maximum displacement from planting of any supporting sole vertex, or the supporting toe or heel on a pivot. It includes the game’s two forward moves. Negative floor values are below ground.

| Clip | Frames | Slip (mm) | Lowest (mm) | Elbow flexion | Knee flexion |
|---|---:|---:|---:|---:|---:|
| notice | 27 | 0.47 | -0.41 | 44.6–154.1° | 65.1–110.1° |
| gulp | 78 | 1.09 | -1.06 | 0.5–153.2° | 0.7–118.4° |
| gulp-hold | 33 | 0.04 | -0.04 | 0.5–108.6° | 79.0–115.3° |
| slam | 45 | 0.58 | -0.53 | 44.6–156.0° | 49.1–113.2° |
| tip | 93 | 0.53 | -1.81 | 0.5–154.1° | 55.7–114.4° |
| fall | 120 | 0.36 | -2.88 | 0.5–153.2° | 16.8–107.9° |
| whirl | 57 | 0.42 | -0.24 | 44.6–152.7° | 75.9–119.1° |
| hurt | 15 | 1.16 | -1.00 | 44.6–154.9° | 79.7–110.4° |
| open | 66 | 0.10 | -0.32 | 0.5–149.9° | 32.8–115.5° |
| killed | 48 | 0.00 | -0.32 | 10.0–137.0° | 63.3–69.0° |
| rise | 33 | 0.11 | -2.72 | 44.6–154.2° | 45.9–103.6° |
| die | 90 | 0.02 | -0.01 | 44.6–154.1° | 0.9–108.3° |

Root translation stayed at zero. Maximum mesh error at graph joins was 0.0002 mm. Both ends of each idle-to-idle action have flat tangents (0.000 mm/s at the seam). No cyclic locomotion was added.

Knees use a forward pole in the hip frame. Elbows bend down or out in the case frame. The checks found 0 reversed bends and 0 limb segments crossing the torso away from the sockets. Blender triangle tests on all integer frames found 0 forearm, hand, shin or foot intersections with the spine, chest, neck or head. The test excludes folds where the sleeve or stocking joins the body.

## Strike timing

Peak speed uses an eighth-frame interval in world space with game travel applied. The full-frame peaks also fall inside the specified windows.

| Clip | Tracked point | Hit (s) | Peak (s) | m/s |
|---|---|---:|---:|---:|
| gulp | middle finger L | 1.15–1.32 | 1.210 | 38.1 |
| gulp | middle finger R | 1.15–1.32 | 1.215 | 42.2 |
| slam | right free corner | 0.62–0.78 | 0.652 | 61.6 |
| tip | top front edge | 1.30–1.42 | 1.310 | 36.3 |
| fall | top front edge | 0.65–0.75 | 0.677 | 31.1 |
| whirl | upper door corner L | 0.75–1.00 | 0.852 | 40.5 |
| whirl | upper door corner R | 0.75–1.00 | 0.856 | 47.4 |

At closure the fingertips average 2.30 m forward and 1.48 m high. The slap reaches 2.20 m. The tipping crown reaches 2.40 m. These distances are relative to the moving root.

## Art review

I reviewed three rounds of front, profile and overhead strips plus black warning silhouettes. The high camera looks over the position of a 1.8 m player at 2.5 m. Revisions focused on the reach, planted pivots, the two palm pushes and the seated collapse.

The tightest bends still crease at the shoulders, elbows and ankles. Brief clipping remains at the door lip and between clothing and wood. The slipper tuck uses the original leg scaling control.

Rebuild with `node blender.mjs make.py`. The local curve helper fills in the missing import in the reference controller. I took the wait and idle boundary keys from the source file.
