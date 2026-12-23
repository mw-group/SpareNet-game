# Mountain hotel  ·  Room and corridor

All 14 files embed the same 1024 × 1024 sRGB JPEG. The paint regions have 10 texels of separation and share trim and material samples across pieces. The two lamp shades use the _shine suffix.

| Asset | Triangles | Limit | Loose shells | W × D × H in metres |
|:--|--:|--:|--:|:--|
| np-bed | 786 | 800 | 3 | 1.000 × 2.050 × 1.100 |
| np-bed-used | 898 | 900 | 3 | 1.000 × 2.050 × 1.100 |
| np-wardrobe | 644 | 700 | 3 | 1.200 × 0.605 × 2.050 |
| np-night | 292 | 300 | 1 | 0.460 × 0.397 × 0.600 |
| np-nightlamp | 232 | 250 | 2 | 0.240 × 0.240 × 0.419 |
| np-seat | 384 | 400 | 1 | 0.443 × 0.497 × 0.920 |
| np-mirror | 294 | 300 | 2 | 0.700 × 0.500 × 1.750 |
| np-door | 280 | 500 | 1 | 0.960 × 0.050 × 2.100 |
| np-frame | 156 | 250 | 1 | 1.240 × 0.268 × 2.240 |
| np-window | 578 | 600 | 6 | 1.500 × 0.251 × 2.300 |
| np-sconce | 276 | 300 | 2 | 0.180 × 0.220 × 0.319 |
| np-rail | 196 | 200 | 1 | 0.900 × 0.340 × 0.800 |
| np-vase | 248 | 250 | 1 | 0.345 × 0.340 × 0.554 |
| np-basin | 484 | 500 | 1 | 0.600 × 0.480 × 0.860 |

Shell counts include the named moving parts and glass, with coincident UV splits welded per mesh. The frame has a 1.00 × 2.12 m clear opening, 120 mm casings and a 200 mm wall return.

## Where the limits show

The door levers are shallow relief to stay within 50 mm overall. The hydrangeas rely on painted florets and still show facets up close. The turned-back blanket has a few angular creases at the sides.

Rebuild from the project folder with `node blender.mjs make.py`.
