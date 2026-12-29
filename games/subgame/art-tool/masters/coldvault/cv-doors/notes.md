# Canyon station hardware

All 13 GLBs embed the same three 4096 × 4096 images. Base colour uses PNG for the wire and grating cutouts. The tangent normal (+Y) and occlusion, roughness and metallic (RGB) maps use JPEG quality 95.

| Asset | Triangles | Limit | Loose shells |
|---|---:|---:|---:|
| vault-door | 22,990 | 25,600 | 182 |
| safe-cage | 9,880 | 14,400 | 91 |
| door-steel | 3,050 | 4,000 | 45 |
| door-double | 6,756 | 7,200 | 86 |
| shutter | 2,668 | 4,000 | 42 |
| stairs | 4,980 | 5,600 | 65 |
| rail | 1,140 | 1,600 | 16 |
| ladder | 1,848 | 2,400 | 28 |
| window | 1,296 | 2,400 | 38 |
| tube-lamp | 936 | 1,600 | 11 |
| lamp-cage | 1,236 | 2,000 | 8 |
| camera | 1,524 | 2,400 | 17 |
| siren | 1,422 | 2,000 | 9 |

Shells count connected mesh pieces before UV and normal splits. Hinge pivots and node names follow the previous exports. The stairs rise 3 m over 5 m. The shutter clears 1.50 m.

## Tradeoffs

The shared atlas bakes surface relief on reusable trims, with additional ray projection from the vault master. Repeated wear is visible on paired doors. Wire and tread cutouts can shimmer at distance. I checked the exports in Blender only.
