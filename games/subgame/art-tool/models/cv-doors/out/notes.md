# Canyon station hardware

All 13 files embed the same 1024 × 1024 RGBA PNG. The wire and grating use alpha cutouts. The light sources use Foundry_shine. The other materials carry the painted light in base colour.

| Model | Triangles | Limit | Loose shells |
|---|---:|---:|---:|
| vault-door | 3188 | 3200 | 59 |
| safe-cage | 1568 | 1800 | 52 |
| door-steel | 414 | 500 | 3 |
| door-double | 820 | 900 | 6 |
| shutter | 430 | 500 | 4 |
| stairs | 686 | 700 | 29 |
| rail | 200 | 200 | 9 |
| ladder | 280 | 300 | 20 |
| window | 120 | 300 | 4 |
| tube-lamp | 172 | 200 | 5 |
| lamp-cage | 242 | 250 | 4 |
| camera | 298 | 300 | 6 |
| siren | 248 | 250 | 1 |

Shells count connected pieces before splitting vertices at UV and normal seams.
The stairs rise 3 m over 5 m. The handrails reach 4.01 m above the lower floor. The safe cage has an open front, as in the turbine hall reference. The shutter has 1.50 m of clearance.

## Limitations

The green panels show mirrored wear up close. The stair handrails and portholes show some facets. The cutout wire can shimmer or fade in distant mip levels. I checked unlit renders in Blender and have not tested the target engine.
