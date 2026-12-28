# Six Town ground tiles

All twelve GLBs embed the same 1024 × 1024 JPEG (413,524 bytes, quality 98). The closest atlas regions are 10 pixels apart. Each material uses only the unlit base colour.

## Comparison with refs

The exported node names, mesh names, assigned materials, origins and per-object bounds were read back from both sets. X and Z run from −480 to +480 mm on every tile, leaving the original 40 mm between neighbours on a 1 m grid. All origins are (0, 0, 0) with identity transforms. Y is up.

| File | Triangles / limit | Shells by object¹ | Y bounds in both (mm) | Largest box difference² (mm) | Names, materials, origin |
|---|---:|---|---|---:|---|
| ground00.glb | 390 / 390 | 1 hard | -120 to 88 | 0.00003 | Match |
| ground01.glb | 390 / 390 | 1 hard | -120 to 88 | 0.00003 | Match |
| ground10.glb | 326 / 340 | 1 hard | -120 to 28 | 0.00003 | Match |
| ground11.glb | 326 / 340 | 1 hard | -120 to 28 | 0.00003 | Match |
| ground20.glb | 302 / 320 | 1 hard | -120 to 10 | 0.00003 | Match |
| ground21.glb | 302 / 320 | 1 hard | -120 to 10 | 0.00003 | Match |
| ground30.glb | 256 / 260 | 1 hard + 3 hard-light | -120 to 24 | 0.00030 | Match |
| ground31.glb | 256 / 260 | 1 hard + 3 hard-light | -120 to 24 | 0.00039 | Match |
| ground40.glb | 260 / 260 | 1 hard + 3 hard-light | -120 to 22 | 0.00003 | Match |
| ground41.glb | 260 / 260 | 1 hard + 3 hard-light | -120 to 22 | 0.00003 | Match |
| ground50.glb | 336 / 360 | 1 hard | -140 to 0 | 0.00003 | Match |
| ground51.glb | 336 / 360 | 1 hard | -140 to 0 | 0.00003 | Match |

¹ Every `hard` object uses mesh `hard` and material `solid`. The four files with `hard-light` retain mesh `hard.001` and material `lit_shine`. Their three glints fill openings in the surface. Joining matching border vertices gives one closed shell per file with no loose pieces.

² Maximum absolute difference across all six bounds of every object, including glints. The shortest edge measures 12.07 mm. No triangles without a common vertex intersect or come within 5 mm of one another.

## Art notes

The winged envelope on the timber is a shallow painted stamp inspired by the courier badge. Up close the grass tips still look angular. In a long run of timber tiles the repeated stamp is more conspicuous than I would like.

Rebuild from the project folder with `node blender.mjs make.py`. The sheet shows the exported colours with shadows on the paper only.
