# Trimmer · side steps

2,400 triangles · 5 closed shells (one body, four blades) · one 512 × 512 JPEG · unlit.
The first 227,464 binary bytes match the reference exactly. Nodes, default pose, mesh, materials, skin and inverse binds are unchanged.

Only `scurries-left` and `scurries-right` are included. Both run for 0.44 s (13.2 frames at 30 fps), with linear keys on all 22 bones. The root stays fixed at the origin. The game supplies 2 m/s along exported X.

The right foot keeps its forward stagger. I used the lower, shorter pickup on the rear left leg in both directions. The wrists trail one long dip while the feet take four steps.

## Decoded GLB checks

| Measure | scurries-left | scurries-right |
|---|---:|---:|
| Game travel | +0.88 m | −0.88 m |
| Step order | L R L R | R L R L |
| Samples checked per clip | 664 (138 keys per channel) | 668 (142 keys per channel) |
| Maximum anchor error, L / R | 0.042 / 0.022 mm | 0.022 / 0.023 mm |
| Worst slip bound within a plant | ≤ 0.085 mm | ≤ 0.047 mm |
| Minimum feet in contact | 1 | 1 |
| Narrowest lateral gap between shoes | 101.3 mm | 101.3 mm |
| Lowest vertex relative to floor | -0.041 mm | -0.023 mm |
| Knee flexion | 25.6–74.5° | 26.6–74.0° |
| Elbow flexion | 67.8–98.1° | 73.7–90.9° |
| Minimum signed joint offset | 75.5 mm | 78.3 mm |
| Blade axis from straight down | 21.9–29.5° | 24.8–26.3° |
| Largest opening between blades | 0.00002° | 0.00002° |
| Maximum absolute hip, chest or head yaw | 0.00006° | 0.00006° |
| Non-adjacent triangle intersections | 0 | 0 |
| Loop endpoint difference | 0 mm | 0 mm |
| Maximum vertex velocity mismatch at seam | 0.230 mm/s | 0.334 mm/s |
| Maximum joint angular velocity mismatch | 0.00021 rad/s | 0.00033 rad/s |
| Opening joint RMS distance to `snips` | 39.6 mm | 37.1 mm |
| Opening ankle error against `snips` | 0.0001 mm | 0.0001 mm |
| Lowest point during 0.16 s crossfade | -8.87 mm | -8.25 mm |

Every frame, every key and a grid at 1/40 frame were sampled. Each planted sole vertex was compared with its fixed world anchor after adding travel. Twice the maximum error bounds drift between any two samples in the same plant.

Knees stayed forward of the hip–ankle line and elbows outward of the shoulder–wrist line. Intersection tests used the skinned triangles with UV duplicates welded. Both static and advancing crossfades from `snips` frame zero were sampled 49 times each, with no intersections.

No blows, held warnings or HIT events occur. The black row shows moving footwork. There is no strike speed to report.

## Art review

Six passes of twelve views per loop from the front, side and over the hero’s shoulder. The least clear angle is the exact side, where the two closed shears briefly line up in the rightward loop.

Rebuild with `node blender.mjs make.py`, then `python3 -B verify.py` and `python3 -B plate.py`.
