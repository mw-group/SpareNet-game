# Nagi · Windbend

**3,998 triangles** · One embedded 1024 × 1024 JPEG, with 10 px between UV charts. The atlas covers 71.4% of the image before padding.

**5 loose shells** after welding UV splits within each mesh. `frame` has 3 (rider, chassis, steering assembly). `frame-light` has 2 (headlamp and tail lamp). The lenses meet the body at shared boundaries. Wheels are separate game assets.

## GLB comparison

I read both files. The two mesh names, their materials (`solid` and `lit_shine`), the rest bounds and all 15 bone names, parents, rest transforms and inverse bind matrices match. The highest point is 1.752930 m above the origin. The wheel-free height is 1.461914 m.

`frame` · `fork` · `hubF` · `hubR` · `hips` · `spine` · `head` · `armL` · `foreL` · `armR` · `foreR` · `thighL` · `shinL` · `thighR` · `shinR`

All six action names, channels, sampled values, times and interpolation modes match. Durations run from the first key to the last, in seconds.

| Motion | First key in both | Reference length | Export length |
| --- | ---: | ---: | ---: |
| air | 0.000000 | 0.375000 | 0.375000 |
| cheer | 0.000000 | 1.041667 | 1.041667 |
| fall | 0.041667 | 2.083333 | 2.083333 |
| lean | 0.041667 | 1.250000 | 1.250000 |
| stunt | 0.041667 | 0.916667 | 0.916667 |
| wait | 0.000000 | 3.041667 | 3.041667 |

## Remaining compromises

The scarf follows the neck and torso, with limited flutter. The inner hip crease gets tight in `fall`. The original poses lift the gloves off the grips in `wait` and `cheer` and leave a gap during the airborne stunt.

Rebuild with `node blender.mjs make.py`. The sheet uses the reimported GLB with unlit color.
