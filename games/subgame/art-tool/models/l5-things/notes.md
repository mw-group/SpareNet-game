# The Great Head Post Office

One 1024 × 1024 JPEG is embedded byte-for-byte in all twelve files. The sheet uses the 512 × 512 reduction, with ground clipping and soft presentation shadows. Each view is scaled to fit.

| Asset | Triangles | Limit | Connected shells |
| --- | ---: | ---: | ---: |
| m5-shelf | 358 | 360 | 1 |
| m5-shelf-far | 28 | 30 | 1 |
| m5-shelf-low | 216 | 220 | 1 |
| m5-desk | 514 | 520 | 2 |
| m5-chute | 340 | 340 | 5 |
| m5-trolley | 360 | 360 | 1 |
| m5-lamp | 230 | 240 | 1 |
| m5-heap-a | 198 | 200 | 1 |
| m5-heap-b | 416 | 420 | 1 |
| m5-heap-b-far | 40 | 40 | 1 |
| m5-loose | 60 | 60 | 7 |
| m5-letter | 258 | 260 | 4 |

Shells count surfaces joined at mesh vertices before UV and normal splits. The desk includes its stool. The chute has four falling letters. Both far shells are closed.

Most pigeonholes rely on painted depth. The rose and wax show facets up close, and the loose mail tapers into the floor at a few corners. At the 60 m switch the far drift loses some parcel edges and the rear shelf badge softens.

Rebuild with `node blender.mjs make.py` from the project folder. Add `-- review` for six views per model in `tmp/`.
