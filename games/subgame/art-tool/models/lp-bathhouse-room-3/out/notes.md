# room3 · Bathhouse Terrace

11,826 triangles of 11,860 allowed. One connected shell after joining identical positions across UV seams. One embedded 2048 × 2048 JPEG, quality 96, with at least 12 pixels between painted panels.

## GLB comparison

The build script read both GLBs and checked the following values in glTF coordinates, in metres with Y up.

| Check | Reference | Export |
| --- | --- | --- |
| Object / mesh | hard / hard | hard / hard |
| Material | solid | solid |
| Origin | (0, 0, 0) | (0, 0, 0) |
| Transform | Identity | Identity |
| Minimum | (-5.757391, -0.807209, -7.500000) | (-5.757391, -0.807209, -7.500000) |
| Maximum | (5.757391, 2.100000, 7.500000) | (5.757391, 2.100000, 7.500000) |
| Dimensions | (11.514782, 2.907209, 15.000000) | (11.514782, 2.907209, 15.000000) |
| Triangles | 9,124 | 11,826 |

The bounding boxes match within 0.001 mm. Both flat decks run from X = −3.396 to 3.496 m and Z = −6.596 to 6.596 m at Y = 0. The rail heights and drying post locations match. Board joints are painted. The left rail feet sit in sloped trim beyond the floor edge.

The export has UVs and normals. It has no vertex colours, animation, morph targets, lights, cameras or compression on the mesh. The outer underside is open.

## Art review

The roof courses repeat visibly from above, and the smaller flowers look angular up close. The baked shadows stay fixed throughout the day.

Rebuild with `node blender.mjs make.py`. The optional `-- ref` argument renders the original room separately.
