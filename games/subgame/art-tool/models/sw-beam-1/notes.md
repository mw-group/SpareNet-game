# The Beam

All 18 GLBs embed the identical 1024 × 1024 JPEG. Each has one mesh named `hard` and one unlit material named `set`.

| Part | Near triangles | Far triangles | Near shells | Far shells |
|---|---:|---:|---:|---:|
| sw-paperwall | 188 | 20 | 1 | 1 |
| sw-doorpaper | 34 | 14 | 1 | 1 |
| sw-kneelstone | 120 | 20 | 1 | 1 |
| sw-axle | 480 | 60 | 1 | 1 |
| sw-beampiece | 24 | 24 | 1 | 1 |
| sw-beamend | 256 | 52 | 2 | 1 |
| sw-panrim | 24 | 20 | 1 | 1 |
| sw-panpin | 180 | 36 | 2 | 1 |
| sw-pointer | 16 | 16 | 1 | 1 |

Shells count connected surfaces after welding the UV and normal splits. The separate near pieces are the chain link and the removable pan pin with its pull ring. Open borders are intentional.

The axle feet and the top corners of the stacks still change shape at the distance switch. The distant nail and pan post lose their open eyes. The last loose sheet uses the four-centimetre minimum and reads heavier than I would like.

Rebuild from the workspace with `node blender.mjs make.py`. Run `node blender.mjs make.py review` for turnarounds and a 45 m comparison in `tmp/`.
