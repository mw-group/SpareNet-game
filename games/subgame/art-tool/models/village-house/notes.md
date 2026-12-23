# Mulberry Cottage

| Model | Triangles | Embedded base colour | Loose shells |
| --- | ---: | --- | --- |
| Near | 2,462 | 1024 × 1024 PNG | 1 body and 3 panes |
| Far | 158 | 256 × 256 PNG | 1 closed shell |

The near body has 2,456 triangles and is open at −1 m. The three panes share the `hard-light` mesh and `lit_shine` material. The far bake includes their daytime colour. Minimum island gaps are 10.7 px near and 9.2 px far.

The flowers look a little angular from the ends of the boxes. At 60 m the shingle edges soften and the ridge tips lose some curl.

Rebuild with `node blender.mjs make.py`. Add `-- compare review` for close views and distance checks in `tmp/`.
