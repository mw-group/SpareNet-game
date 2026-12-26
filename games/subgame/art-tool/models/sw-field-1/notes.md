# Dropfields I

The 16 files embed byte-identical copies of one 1024 × 1024 JPEG. Each has one unlit material `set` and one mesh `hard`. Shell counts use welded positions.

| Piece | Near triangles | Far triangles | Shells near / far |
|---|---:|---:|---:|
| sw-heap | 126 | 10 | 1 / 1 |
| sw-heap-top | 108 | 16 | 1 / 1 |
| sw-chairs | 188 | 40 | 4 / 4 |
| sw-chair | 76 | 16 | 1 / 1 |
| sw-leaf | 84 | 12 | 1 / 1 |
| sw-wardrobe | 116 | 12 | 1 / 1 |
| sw-bed | 130 | 20 | 1 / 1 |
| sw-clock | 96 | 12 | 1 / 1 |

## Where it shows

* The chairs lose leg detail at 45 m. Side silhouette intersection over union measured 62% for the single and 55% for the row, below 85%. I kept four closed chairs in the far row to preserve the gaps. The row’s stone risers are painted into its front legs.
* Both hill pieces keep their joining edges open at both distances. The repeated cupboard and chair are still visible in a long stack.
* The far bed loses the raised pillow and front feet. The side profile changes most at the headboard.

Rebuild with `node blender.mjs make.py`. The five painted sources, concept and built-in image prompts are in `paint/`. The trim coordinates in `paint/layout.json` run from the top left in pixels.

The paintings paint/fall paint/joinery paint/linen paint/rope paint/wall lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
