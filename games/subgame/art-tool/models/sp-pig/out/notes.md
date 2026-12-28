# Apricot · sp-pig

5,498 triangles. One embedded 1024 × 1024 JPEG shared by both unlit materials. The UVs use 85.0% of the atlas with 10 px between chart rectangles.

Three shells after welding UV seams within each object. `body` has one (4,934 triangles). `team` has the scarf and pompom (564 triangles). The matching borders share positions and weights. Together they form one closed surface.

The motion rows preview a tomato-red multiplier. The file keeps the team wool neutral. The skull sits under the cap at 1.20 m, with the pompom reaching 1.45 m.

## Motion review

I checked 876 sampled frames. The deepest vertex contact I estimated was 19.6 mm. The check does not cover interpolation between samples.

The ankles still narrow at full stride, and the raised sleeve pinches in the widest celebration pose. I would improve those bends first.

## GLB comparison

Read `refs/sp-moves.glb` and `out/sp-pig.glb`. All 42 bone names match in order. Rest transforms, parent links, inverse bind matrices, animation channels, sampled times and values match. All 21 action names and durations agree.

| Action | Reference (s) | Pig (s) |
|---|---:|---:|
| idle | 2.40 | 2.40 |
| walk | 0.80 | 0.80 |
| run | 0.50 | 0.50 |
| knead | 1.20 | 1.20 |
| carry | 2.00 | 2.00 |
| carry-run | 0.50 | 0.50 |
| aim | 1.00 | 1.00 |
| throw | 0.70 | 0.70 |
| throw-big | 1.30 | 1.30 |
| hit | 0.50 | 0.50 |
| fall-back | 1.10 | 1.10 |
| fall-front | 1.10 | 1.10 |
| up | 1.00 | 1.00 |
| up-front | 1.00 | 1.00 |
| dizzy | 2.00 | 2.00 |
| dodge | 0.60 | 0.60 |
| slide | 1.00 | 1.00 |
| glad | 2.40 | 2.40 |
| glad-2 | 2.00 | 2.00 |
| sad | 2.80 | 2.80 |
| sad-2 | 2.60 | 2.60 |

Rebuild with `node blender.mjs make.py`. The source file `skin.npz` holds the reviewed sculpt adjustments and weights. Use `node blender.mjs make.py -- solve` to recompute them from scratch. Floating-point differences can affect the fit.
