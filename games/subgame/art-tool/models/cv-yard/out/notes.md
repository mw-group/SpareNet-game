# Canyon Research Station · Yard

All twelve GLBs embed the same 1024 × 1024 RGBA PNG. The fence, barbed wire and scrub use alpha cutouts. Only the tripod lamp glass uses `Depot_shine`.

| Model | Triangles | Limit | Loose shells | Width × depth × height (m) |
|---|---:|---:|---:|---:|
| van-police | 2,218 | 2,600 | 15 | 2.1 × 5.4 × 2.5 |
| truck-robbers | 2,350 | 2,600 | 22 | 2.1 × 5.6 × 2.3 |
| car-wreck | 946 | 1,800 | 9 | 1.7 × 4.4 × 1.35 |
| gate | 872 | 900 | 7 | 5 × 0.36 × 3 |
| fence | 280 | 300 | 6 | 3 × 0.27 × 2.6 |
| lamp | 380 | 400 | 6 | 1.5 × 0.56 × 5 |
| lamp-work | 490 | 500 | 12 | 0.99 × 0.94 × 1.7 |
| rock-a | 480 | 500 | 1 | 2.6 × 1.99 × 1.9 |
| rock-b | 356 | 400 | 1 | 1.8 × 1.28 × 1 |
| scrub | 172 | 200 | 13 | 1.23 × 1.12 × 1 |
| barrier-arm | 282 | 400 | 4 | 4 × 0.45 × 1.22 |
| booth | 638 | 1,400 | 8 | 1.8 × 1.8 × 2.6 |

Shells count connected geometry before splitting vertices for UVs and normals. The scrub measurement is its height. The two views on the sheet are scaled to fit.

## Limitations

The shared atlas falls short of 5 px/cm on many large faces. Vehicle sides average about 1 px/cm. Close up, the glass reflections stay fixed and the rock strata repeat. Fine cutouts may thin at distant mip levels.

Separate fittings meet or intersect at their mounts. Visibility and 5 mm clearance checks use sampled rays, so small overlaps can remain.

## Rebuild

Run `node blender.mjs make.py` from the project folder. The build uses the two saved art plates and the installed Python 3 with Pillow and NumPy. Run `node blender.mjs make.py -- roundtrip` for the imported eye-height preview.
