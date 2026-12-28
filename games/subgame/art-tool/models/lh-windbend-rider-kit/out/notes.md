# Windbend rider kit

- 4,000 triangles across 3 connected shells after welding UV and material splits. The rider, chassis and steering assembly each form a closed surface.
- One 1024 × 1024 embedded Base Color JPEG, quality 99. The UVs cover 82% of the atlas with 12 px between chart rectangles.
- Rest height 1.461918 m, from 0.291012 to 1.752930 m above the wheel contact plane. Both wheel spaces are open.
- Unlit colour includes the highlights, folds and occlusion. Skinning uses at most two weights per vertex.

## GLB comparison

Read back both files. The mesh object and mesh data names match, with **frame** using solid, **frame-light** using lit_shine.

All 15 bone names, node transforms, hierarchy and inverse bind matrices match. The bones are frame, fork, hubF, hubR, hips, spine, head, armL, foreL, armR, foreR, thighL, shinL, thighR, shinR.

All six actions have identical targets, time samples, interpolation and transform values. Lengths use the final timestamp in seconds. Both files retain the original first keys.

| Action | First key | Reference length | Export length |
| --- | ---: | ---: | ---: |
| air | 0.000000 | 0.375000 | 0.375000 |
| cheer | 0.000000 | 1.041667 | 1.041667 |
| fall | 0.041667 | 2.125000 | 2.125000 |
| lean | 0.041667 | 1.291667 | 1.291667 |
| stunt | 0.041667 | 0.958333 | 0.958333 |
| wait | 0.000000 | 3.041667 | 3.041667 |

## What I would refine

The tightest lean and fall poses still show some clipping at the collar, elbows and bike contacts. The glove fingers share a curled silhouette, so their separation relies on the paint up close.
