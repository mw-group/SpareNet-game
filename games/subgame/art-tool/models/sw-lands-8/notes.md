# sw-keepsakes

176 triangles · 6 closed shells · one mesh `hard` · one unlit material `set`  
1024 × 1024 JPEG · 11 px minimum UV island gap · no UV overlaps

| Piece | Triangles | Mean RGB / 255 |
| --- | ---: | ---: |
| Bowl | 48 | 67.5 |
| Yarn | 22 | 77.5 |
| Reel | 36 | 71.6 |
| Button | 38 | 76.1 |
| Marble | 18 | 68.7 |
| Pencil | 14 | 68.6 |

Brightness is sampled from the JPEG and weighted by surface area. All six pieces rest at Y = 0. I kept the original origin and used the new dimensions because the 26 cm bowl alone exceeds the old 20 cm group width.

**JPEG verification**  
`make.py` reads the image buffer view back from the GLB and compares all 321,136 bytes.

- Source SHA-256 `6c3f8eca13f2f98ea575d55ed2c1d404811fb3e2242710cbc1501232d8c461c0`
- Embedded SHA-256 `6c3f8eca13f2f98ea575d55ed2c1d404811fb3e2242710cbc1501232d8c461c0`

**What still shows**  
The reel flares taper sharply, and the yarn's facets show in close-up. At 7 m the button holes merge into one light mark.

Rebuild from the workspace root with `python3 make.py` using NumPy and Pillow.
