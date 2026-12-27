# The Upside-Down

The accepted mesh has **2,792 triangles**, 1 connected shell and one embedded 1,024 × 1,024 JPEG, Flax. The geometry, UVs, normals, skin weights, inverse bind matrices and image bytes match the source. Its node hierarchy, materials and rest transforms are unchanged. Only the 13 requested actions are present. Each keys all 28 bones at 30 fps with linear interpolation and extra samples. Root translation stays zero.

## Timing

Peak speed uses each skinned palm’s centroid over successive baked keys, including the game’s 2.4 m forward step in `leap`. Times mark interval midpoints. Both the wrists and the fingers peak in the same intervals.

| Attack | Hit window (s) | Peak (s) | Left / right palm (m/s) |
|---|---:|---:|---:|
| drop | 0.95–1.10 | 1.025 | 10.22 / 10.75 |
| leap | 0.90–1.15 | 0.958 | 15.69 / 15.35 |

- **Drop** holds one hand down, then opens both arms. At 0.95 s the eye line is 1.75 m below the boards. The staggered wrists average 2.05 m at 1.08 s. The hold draws up 123 mm.
- **Leap** holds the chest at 1.10 m through the warning. The engine supplies the initial 1.30 m extra elevation, descent and forward step. No foot plants during travel. Fingertips reach 1.60 and 1.64 m forward at 1.00 s.
- **Transitions** use `cling` to enter `open` and the final pose of `open` to start `climb`, `killed` and `die`. Notice finishes looking down. All specified joins differ by less than 0.001 mm on the deformed mesh.

## Contact and loops

- In `creeps`, add 0.95 m/s along glTF +Z. Left and right hands plant for 17 frames starting at 0 and 24. Feet plant for 27 frames starting at 21 and 45, modulo 48. Maximum world drift at a planted joint was **0.12 mm**. Including the flexible wrist and ankle seams, maximum vertex drift was 13.9 / 13.7 mm for the hands and 16.6 / 16.5 mm for the feet.
- Maximum drift at the hooked toes in `drop` was 1.31 mm. The hands in `arrives` stayed within 5.3 mm and the flat feet in `climb` within 7.2 mm.
- Loop seam error on the skin was below 0.001 mm. The largest incoming versus outgoing velocity difference was 0.00040 m/s for `cling` and 0.00044 m/s for `creeps`, using 0.001-frame one-sided samples.

## Skin checks

Checked the exported GLB at every quarter frame and all additional keys, 2,603 samples total. Zero nonadjacent triangle crossings and zero elbow or knee pole reversals. Bend is measured from straight. Clearance is the closest vertex to its floor or ceiling, negative for compression.

| Clip | Seconds | Clearance (mm) | Elbow and knee bends |
|---|---:|---:|---:|
| notice | 0.80 | 1.50 | 67.3°–106.9° |
| drop | 2.90 | 0.69 | 2.4°–108.0° |
| drop-hold | 1.00 | 1.43 | 2.4°–98.2° |
| hurt | 0.60 | 0.04 | 2.4°–106.2° |
| leap | 1.70 | 399.99 | 2.1°–127.5° |
| leap-hold | 0.80 | 399.99 | 2.4°–126.8° |
| cling | 3.60 | 399.99 | 2.4°–126.8° |
| arrives | 0.70 | 1.20 | 2.1°–101.9° |
| climb | 1.00 | 0.75 | 2.4°–138.7° |
| open | 2.20 | 8.37 | 2.4°–126.8° |
| killed | 1.60 | 5.61 | 2.4°–130.4° |
| die | 3.00 | -3.71 | 8.3°–109.3° |
| creeps | 1.60 | 1.46 | 16.2°–134.0° |

## Limitations

The missed grab reaches 2.52 m below the ceiling with the toes anchored and the original bone lengths. That leaves 18 cm to the 2.70 m limit. The high crest still masks part of the embrace head-on. I checked the grips against the supplied distances without a hero or sword mesh.

## Rebuild

Run `node blender.mjs make.py` once, then `python3 review.py draw skip`, `python3 publish.py` and `python3 report.py`. The three-view strips in `tmp/` use front, side and over-the-shoulder cameras. The missing reference curve helper is replaced only for the neutral control values, recovered from the supplied bind matrices.
