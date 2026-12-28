# Haru / Windbend

3,996 triangles, one 1024 × 1024 JPEG base color, 11 px between UV charts. 17 loose shells after welding UV and material boundaries, including one continuous rider and 16 mechanical parts. The wheels are separate game assets. The model bounds match the source on all axes, from 0.291016 to 1.752441 m above the origin in the bind pose.

## GLB comparison

Read `refs/rider-haru.glb` and `out/lh-windbend.glb` after export. Mesh names match (frame, frame-light), as do the materials used by them (solid, lit_shine). All 15 joints, their hierarchy, rest transforms and inverse bind matrices match.

frame, fork, hubF, hubR, hips, spine, head, armL, foreL, armR, foreR, thighL, shinL, thighR, shinR

All six action names, channels, interpolation modes, sample times and values match. Times below are in seconds. The span excludes any leading offset.

| Motion | Reference keys | Export keys | Span in both |
| --- | ---: | ---: | ---: |
| air | 0.000000–0.375000 | 0.000000–0.375000 | 0.375000 |
| cheer | 0.000000–1.041667 | 0.000000–1.041667 | 1.041667 |
| fall | 0.041667–2.125000 | 0.041667–2.125000 | 2.083333 |
| lean | 0.041667–1.291667 | 0.041667–1.291667 | 1.250000 |
| stunt | 0.041667–0.958333 | 0.041667–0.958333 | 0.916667 |
| wait | 0.000000–3.041667 | 0.000000–3.041667 | 3.041667 |

## Limitations

Painted finger separations share a curled glove silhouette. Hand and foot contact shifts in the source motions. There is some clipping at the tank in deep leans and pinching around the hips during the stunt and crash.

Run `node blender.mjs make.py` from the project folder to rebuild.
