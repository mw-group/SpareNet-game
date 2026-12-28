# Pepa · Windbend

3,994 triangles. One embedded 1024 × 1024 JPEG shared by `solid` and `lit_shine`. The atlas uses 10 px gutters. Maximum 3 influences per vertex.

22 loose shells counting the two mesh objects separately (20 in `frame`, 2 in `frame-light`), after welding UV seams by position. The lamp rims meet the frame at shared boundaries, giving 20 components across both objects. The entire rider is one connected surface. Wheel geometry is external.

## Binary comparison

Both GLBs have the same two mesh names, `frame` and `frame-light`. Their vertical bounds match at 0.291016–1.752930 m. The hierarchy, rest transforms and inverse bind matrices match.

All 15 bone names match in skin order.

`frame`, `fork`, `hubF`, `hubR`, `hips`, `spine`, `head`, `armL`, `foreL`, `armR`, `foreR`, `thighL`, `shinL`, `thighR`, `shinR`

All six action names, target channels, interpolation modes, sample times and values match. Durations below are last timestamp minus first. Frame numbers use 24 fps.

| Action | Frames | Source (s) | Export (s) |
| --- | --- | --- | --- |
| air | 0–9 | 0.375000 | 0.375000 |
| cheer | 0–25 | 1.041667 | 1.041667 |
| fall | 1–51 | 2.083333 | 2.083333 |
| lean | 1–31 | 1.250000 | 1.250000 |
| stunt | 1–23 | 0.916667 | 0.916667 |
| wait | 0–73 | 3.041667 | 3.041667 |

Blender evaluated 215 frames after reimport. No zero-area triangles were found in the skinned rider.

## Remaining limits

The inner elbow pinches in the fastest fall and stunt poses. As in the source, the hands hover above the grips in `wait` and the lowered hand clears its grip in `cheer`.
