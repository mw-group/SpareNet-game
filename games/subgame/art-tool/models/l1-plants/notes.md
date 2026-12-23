# Valley plants

All eleven GLBs embed the same opaque 512 × 512 JPEG. The double-sided material is `set`. Shells count connected parts before UV splits, including parts joined at a vertex.

| Model | Triangles | Limit | Shells |
| --- | ---: | ---: | ---: |
| tuft | 29 | 30 | 5 |
| mead | 47 | 48 | 9 |
| flower-a | 48 | 48 | 6 |
| flower-b | 48 | 48 | 6 |
| flower-c | 48 | 48 | 6 |
| wheat | 64 | 64 | 8 |
| cabbage | 88 | 90 | 1 |
| fern | 90 | 90 | 1 |
| reed | 80 | 80 | 8 |
| hay | 110 | 110 | 1 |
| bloom | 892 | 900 | 21 |

The sheet shows the plants at the soil line. The files retain the buried sections and the reference fern’s 0.295 m clearance above its origin.

The sharpest bends in the grass and cabbage still look angular up close. Some wheat ears and flower stems become very thin when viewed edge-on.

Rebuild from the project folder with `node blender.mjs make.py`.

The paintings paint/flowers paint/leaves paint/straw lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
