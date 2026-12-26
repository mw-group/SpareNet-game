# Weighing Gate · II

Each file embeds the same 1024 × 1024 JPEG. Shells are counted after welding coincident positions across UV and normal splits.

| Model | Near triangles | Shells | Far triangles | Shells | Overlap |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw-gallery | 418 | 24 | 44 | 1 | 57–67% |
| sw-hoist | 400 | 16 | 60 | 1 | 63–67% |
| sw-scale | 640 | 18 | 70 | 1 | 62–77% |
| sw-scale-small | 260 | 13 | 24 | 1 | 78–88% |
| sw-crates | 160 | 5 | 30 | 1 | 91–95% |

Overlap measures silhouette intersection over union at eight horizontal angles, including the buried roots. Only the freight clears 90% throughout. The hanging ropes merge at distance, the hoist loses its knee brace, and the gallery rail fills in. The small balance loses its pans and papers.

The two scale bases extend 30 cm below grade. Gallery ends stay open for adjoining bays. Some separate timbers and cords extend into their seats at the joints. The wall, mist and ground shadows appear only on the sheet.

Rebuild with `node blender.mjs make.py -- all`.

The paintings paint/cliff paint/concept paint/metal paint/stone paint/wood lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
