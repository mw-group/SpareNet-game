# Olle · Windbend

3,986 triangles · one 1024 × 1024 base-color JPEG · 27 loose shells after welding matching positions across UVs and materials.
Counting each mesh separately gives 27 in `frame` and 3 in `frame-light`. The light panels share their rims with the bodywork.
The UV triangles cover 74.8% of the atlas with 10 px between chart boxes. The largest number of bone influences is 4.

## GLB comparison

Both files span 0.291016 to 1.752441 m vertically in the rest pose. Both use meshes `frame` and `frame-light` with `solid` and `lit_shine`, respectively.

All 15 joint names, rest transforms and inverse bind matrices match.

`frame`, `fork`, `hubF`, `hubR`, `hips`, `spine`, `head`, `armL`, `foreL`, `armR`, `foreR`, `thighL`, `shinL`, `thighR`, `shinR`.

All six clips have identical channel targets, interpolation, sample times and values. Length is the last key time minus the first key time.

| Motion | Original length (s) | Export length (s) | Key range in both files (s) |
|---|---:|---:|---:|
| air | 0.375000 | 0.375000 | 0.000000–0.375000 |
| cheer | 1.041667 | 1.041667 | 0.000000–1.041667 |
| fall | 2.083333 | 2.083333 | 0.041667–2.125000 |
| lean | 1.250000 | 1.250000 | 0.041667–1.291667 |
| stunt | 0.916667 | 0.916667 | 0.041667–0.958333 |
| wait | 3.041667 | 3.041667 | 0.000000–3.041667 |

I reimported the GLB in Blender and checked the mesh at 215 poses across all six motions.

## What I would refine

The hip crease still looks angular in the widest stunt split. Fingers share a curled glove surface, so the painted gaps soften at distance. The original wait pose lifts the hands clear of the grips.
