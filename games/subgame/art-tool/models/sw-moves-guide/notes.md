# The lamp keeper

| File | Triangles | Colour | Loose shells | Clips |
| --- | ---: | --- | ---: | ---: |
| sw-moves-guide.glb | 7,998 | 1024 × 1024 JPEG and the original 256 × 512 hair mask PNG | 22 | 14 |
| sw-guide-far.glb | 1,200 | 256 × 256 JPEG | 11 | 7 |

Shells count connected surfaces per mesh after welding UV and normal splits. The near geometry, paint, weights, bind matrices and rest nodes match the supplied GLB. No weight repairs. Both files have 60 bones and linear translation and rotation tracks on every bone at 30 fps. The seven shared animations match sample for sample.

## Playback checks

Read back 2,924 near and 2,065 far samples, including end keys. Root translation stayed zero. Every one-shot matched its specified start and end. Look and speech head and eye axes stayed within 4.90° of forward.

All distances below are millimetres. Feet gives maximum 3D toe-tip distance from the origin in air or maximum sole travel on the ground. Join gives the largest change in any skinned vertex’s per-frame displacement across a loop boundary. All loop endpoint positions matched exactly.

| Action | Seconds | Feet | Lowest Y | Elbow flexion | Knee flexion | Join |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| idle | 16.0 | 14.4831 | 0.7197 | 85.9–87.8° | 2.7–11.2° | 0.0099 |
| look | 10.0 | 14.4674 | 0.7198 | 85.9–87.0° | 2.7–10.7° | 0.0075 |
| up | 1.2 | 13.9217 | 0.7199 | 86.2–87.6° | 2.7–4.2° | — |
| talk | 8.0 | 14.4605 | 0.7197 | 86.0–87.1° | 2.7–10.9° | 0.0102 |
| talk2 | 9.0 | 14.4638 | 0.7198 | 54.7–87.1° | 2.7–10.8° | 0.0079 |
| talk3 | 9.0 | 14.4638 | 0.7199 | 85.8–135.6° | 2.7–10.8° | 0.0079 |
| nod | 1.8 | 13.9550 | 0.7199 | 86.1–88.0° | 2.7–4.5° | — |
| raise | 2.4 | 13.9842 | 0.7199 | 86.2–108.7° | 2.7–4.9° | — |
| farewell | 2.6 | 13.9932 | 0.7198 | 85.3–88.7° | 2.7–4.9° | — |
| cord | 2.4 | 13.9841 | 0.7200 | 86.2–88.7° | 2.6–10.0° | — |
| sway | 2.6 | 13.9932 | 0.4378 | 82.9–92.2° | 2.7–6.8° | — |
| ground-idle | 14.0 | 0.0003 | -0.0003 | 86.8–88.4° | 2.7–13.5° | 0.0004 |
| ground-look | 10.0 | 0.0003 | -0.0003 | 85.7–87.3° | 2.7–13.5° | 0.0005 |
| ground-talk | 8.0 | 0.0002 | -0.0002 | 85.9–87.3° | 2.7–13.5° | 0.0007 |

Across both files the largest wrist bend was 58.7°. Held wrists deviated by less than 0.001 mm from their lamp targets. Ground contact error was under 0.001 mm. The knees stayed at least 8.97 mm forward of the hip–ankle line. Elbows stayed at least 90.97 mm below the shoulder–wrist line. Triangle tests found no limb-through-trunk, sleeve-through-lamp or hair-through-body crossings. Tests exclude adjacent faces, eye sockets, the seal, hair against itself and the rigid bail against its own lamp.

## Distance and close-ups

Resampled the sash edges, cuffs and hem from the near skin. Average silhouette coverage intersection over union at 12 m rose from 94.59% to 96.99% across 84 front views at 1080 px and 55° vertical field of view. The sheet includes four enlarged overlays.

The fine outer locks and separate fingers still simplify at the switch. The accepted lips share one painted seam, so the jaw and corners suggest quiet syllables without a visible mouth interior. The downward glance in talk3 stays shallow to keep both eyes in view.

Rebuild with `node blender.mjs make.py`. The 12-frame front, profile, player and portrait proofs are in `tmp/strips/`. The before-and-after overlay is in `tmp/overlay.png`.
