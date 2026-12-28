# Galley cook

4,936 triangles · 1 connected shell · 1.137207 m tall · up to 3 weights per vertex  
One embedded 1024 × 1024 JPEG, quality 98. The UVs cover 79% of the image with a minimum 10 px gap.

## GLB comparison

I read `refs/cook0.glb` and `out/lh-supper.glb` after export. Both have mesh `soft`, material `wax`, armature `cook0` and the same 10 bones. The hierarchy, rest transforms and inverse bind matrices match exactly.

`hips`, `chest`, `head`, `armL`, `foreL`, `armR`, `foreR`, `tail`, `legL`, `legR`

All seven action names, durations and original key values match. The export samples at 24 fps from time zero.

| Action | Source (s) | Export (s) |
|---|---:|---:|
| chop | 0.458333 | 0.458333 |
| glad | 0.791667 | 0.791667 |
| haul | 0.541667 | 0.541667 |
| hold | 3.041667 | 3.041667 |
| idle | 3.041667 | 3.041667 |
| scrub | 0.625000 | 0.625000 |
| walk | 0.541667 | 0.541667 |

All 224 sampled poses passed the nonadjacent triangle intersection check. The sheet shows chop, scrub, hold, haul, walk and glad from left to right.

## Art note

The cheek whiskers read well head-on but flatten in profile. The raised paws still look a little narrow at the wrists in glad.
