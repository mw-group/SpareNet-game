# Goro · Windbend 05

3,911 triangles across 25 loose shells after welding matching positions. Counting each object separately gives 25 shells for the main mesh and two for the light lenses. One continuous suit from the collar through the gloves and boots. The helmet and face form a second shell. The wheel hubs remain free.

One embedded 1024 × 1024 JPEG supplies both base colors. UV coverage is 77.6% with 10 px minimum island spacing. The rest pose spans 0.291016 to 1.752441 m vertically, matching the reference.

## File comparison

Read back `refs/rider-goro.glb` and `out/lh-windbend-rider-goro.glb`. Both meshes and their materials match in order, `frame` with `solid` and `frame-light` with `lit_shine`. All 15 bone names, node transforms, parent links and inverse bind matrices match.

`frame`, `fork`, `hubF`, `hubR`, `hips`, `spine`, `head`, `armL`, `foreL`, `armR`, `foreR`, `thighL`, `shinL`, `thighR`, `shinR`

All six action names, channels, sample times and sample values match exactly. Length is the last key time minus the first, in seconds.

| Action | Reference | Export | Key range in both |
| --- | ---: | ---: | ---: |
| air | 0.375000 | 0.375000 | 0.000000 – 0.375000 |
| cheer | 1.041667 | 1.041667 | 0.000000 – 1.041667 |
| fall | 2.083333 | 2.083333 | 0.041667 – 2.125000 |
| lean | 1.250000 | 1.250000 | 0.041667 – 1.291667 |
| stunt | 0.916667 | 0.916667 | 0.041667 – 0.958333 |
| wait | 3.041667 | 3.041667 | 0.000000 – 3.041667 |

## Remaining compromises

The thighs clip the jacket during the tight tuck in `fall`. Deep bends can pinch the elbows and underarms. The painted cooling fins soften in close profile.

Rebuild from the project folder with `node blender.mjs make.py`. The face painting and tiger markings use the original turnaround in `concept.png`.
