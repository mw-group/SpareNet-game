# The High Pan · VII

| Model | Near triangles | Far triangles | Lowest sampled overlap |
|---|---:|---:|---:|
| sw-robe-a | 392 | 50 | 86.2% |
| sw-robe-b | 392 | 50 | 85.7% |
| sw-knot-taut | 99 | 13 | 89.8% |
| sw-knot-slack | 120 | 24 | 85.1% |
| sw-mat | 112 | 24 | 85.3% |
| sw-window-shut | 220 | 44 | 92.9% |
| sw-lamphook | 96 | 20 | 86.3% |

Each GLB has one connected shell, zero loose pieces, one mesh named `hard` and one unlit material named `set`. The only open borders are the identical rope ends at 2 m on both taut knots. The mat’s four ends reach 24.9 cm below its top.

## Texture verification

All 14 embedded 1024 × 1024 JPEGs matched `refs/high.jpg` byte for byte. SHA-256 for the original and each extracted image is `24b8af15616a9b15099ad3a07f857b1eed735b364c49f3474986160fd7b48fb8`.

The overlap check used silhouette intersection over union in 113 orthographic directions at 560 × 560. The largest near-to-far difference in area-weighted mean RGB intensity was 2.2 out of 255. The sheet uses fresh Blender imports of the GLBs.

## Tradeoffs

The ten pale marks come from two mirrored groups of brush tips. They read faintly at a distance. The far rose loses the hook opening, the far mat loses the rope ends and the window rim becomes octagonal. The atlas has shared, reused patches, so some islands share texels instead of having independent eight-pixel gutters.
