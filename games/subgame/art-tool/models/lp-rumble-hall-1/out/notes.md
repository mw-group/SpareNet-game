# hall1

14,480 triangles of 14,550. Both materials share one embedded 2048 × 2048 JPEG atlas, quality 96 with 12 px between painted regions. All shading is in base colour.

| Object | Mesh | Material | Triangles | Shells |
| --- | --- | --- | ---: | ---: |
| `hard` | `hard` | `solid` | 11,220 | 16 |
| `hard-light` | `hard.001` | `lit_shine` | 3,260 | 108 |

124 loose shells counted by shared position within each object, joining UV and normal splits. The glow mesh holds the lamps and crystal clusters.

## File comparison

`verify.py` read both GLBs. Object, mesh and material names match. Both files use +Y up, identity transforms and origins at (0, 0, 0). Each object's bounds match within 0.001 mm.

| glTF XYZ in metres | Reference and export |
| --- | --- |
| Minimum | -4.600000, -0.331000, -8.995000 |
| Maximum | 4.600000, 4.494514, 23.495001 |
| Size | 9.200000, 4.825514, 32.490001 |

All 116 sampled contacts agree within 0.01 mm across the approach, foul line, walks, rails, pinsetter, kickbacks, cushion and pit. The centre lane opening is intentional and matches the reference. No intersecting triangles or parallel face overlaps were found in the export checks.

## Art review

I still see the ice facets repeat on the long outside view. The ball highlights are painted, so they stay fixed as the camera moves.

Rebuild with `node blender.mjs make.py`. The sheet uses flat, textured Blender renders of the reimported GLB.
