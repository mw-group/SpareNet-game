# Hearthside

All seven GLBs embed the same 1024 × 1024 JPEG at quality 98. Atlas patches have 10 px of separation. Repeated parts reuse the same UVs.

| Model | Triangles | Limit | Shells | Size above snow |
| --- | ---: | ---: | ---: | --- |
| flag | 470 | 500 | 2 | 2.799 m high |
| arch | 972 | 1000 | 4 | 3.008 m high, 2.991 m opening at ground level |
| lamp | 482 | 500 | 3 | 2.403 m high |
| bench | 436 | 450 | 1 | 1.600 m wide |
| fire | 600 | 600 | 12 | 0.989 m wide |
| sledge | 592 | 600 | 8 | 1.201 m long including rope |
| bunting | 288 | 300 | 8 | 5.000 m between ties at 2.600 m |

Shells are counted per mesh after joining UV seams. Set snow level at Y = 0 in the GLBs. Grounded pieces extend 10 cm below it. The arch banner clears 1.59 m at the centre. The bunting rope extends 2.3 cm past each tie.

The flag, arch and bunting each have a separate near-white `team` mesh and material. `amber_shine` covers the lantern head. `ember_shine` covers the logs and coals. Flames belong to the game effect.

## What I would refine

The wreath and rolled ski tips look faceted up close. The bench fringe and fir needles lose depth when seen edge-on. The sheet adds contact shadows on the paper only.
