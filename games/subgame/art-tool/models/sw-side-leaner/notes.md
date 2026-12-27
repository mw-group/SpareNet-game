# Leaner · lateral walk

2,988 triangles · 1 connected shell after joining UV splits · 1 embedded 1024 × 1024 JPEG · unlit.
The original geometry, UVs, normals, weights, texture and inverse binds match the source byte for byte. All nodes and rest transforms match too.

Only the two side steps are included. Each runs 1.40 s at 30 fps, with linear keys at frames 0–42 for all 25 bones. Root stays fixed at the origin. Add 0.60 m/s along exported +X for left and −X for right, or 0.84 m per cycle. The left foot keeps its forward stagger. The right arm reaches forward for balance on the right step and curls back on the left.

| Measurement | walk-left | walk-right |
|:--|--:|--:|
| Stance frames, wrapping through zero | L 27–9, R 7–29 | L 40–21, R 19–1 |
| Max slip L / R (mm) | 0.52 / 0.17 | 0.26 / 0.31 |
| Deepest floor penetration (mm) | 0.32 | 0.27 |
| Min lateral gap between feet (mm) | 191 | 224 |
| Knee flexion (°) | 30.6–71.4 | 32.6–74.5 |
| Elbow flexion (°) | 36.2–65.4 | 38.1–59.0 |
| Min bend toward pole, knee / elbow (mm) | 106 / 89 | 111 / 84 |
| Max heading error, hips / chest / head (°) | 2.0 / 1.0 / 1.0 | 2.0 / 1.0 / 1.0 |
| RMS vertex distance to idle at cut (mm) | 36.7 | 43.2 |
| Seam velocity difference, angular (°/s) / linear (mm/s) | 0.0003 / 0.0019 | 0.0002 / 0.0000 |

Checked the decoded GLB every tenth of a frame, including the seam. Slip is the largest 3D displacement from touchdown of any of 127 foot and toe vertices per side after adding game travel. At least one sole stays down throughout. Both knees bend forward and elbows bend toward their rear poles. The first and last keys are identical. Velocity differences compare the incoming and outgoing local rotation and translation rates across the cut.

Blender found zero intersections between nonadjacent triangles at all frames and half-frames of both clips. No attacks, held warnings or HIT times apply.

I find the feet harder to distinguish in profile during the gather. I kept the stagger and prioritised the front and elevated game views.

Run `node blender.mjs make.py` from the work folder to rebuild all three files. The supplied motion module imports an absent `refs.rig`, so `support.py` supplies its two-link IK and control math. The pose class and joint frames come from the supplied scripts. Use `python3 -B review.py final` for the large front, profile and elevated strips in `tmp/`.
