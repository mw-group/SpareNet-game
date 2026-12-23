# The High Pass

All nine files embed the same 1024 × 1024 JPEG in the base colour of `set`. The sheet shows the reimported GLBs unlit with the atlas reduced to 512 × 512. Shell counts join vertices across UV seams.

| Model | Triangles | Limit | Loose shells |
| --- | ---: | ---: | ---: |
| m4-lever | 70 | 70 | 1 |
| m4-lever-base | 258 | 260 | 3 |
| m4-flags | 220 | 220 | 12 |
| m4-fence | 197 | 200 | 5 |
| m4-whirl | 105 | 110 | 1 |
| m4-whirl-sails | 158 | 160 | 5 |
| m4-sled | 416 | 420 | 11 |
| m4-snowman | 457 | 460 | 9 |
| m4-star | 120 | 120 | 6 |

The wheel has four sails as requested. The star collectible keeps the three planted stars in the reference. Both moving parts retain their local pivots.

The lever grip still shows facets close up. The straw stars read best from above, and the stitching on the satchel softens at 512.

Rebuild from the project folder with `node blender.mjs make.py`.
