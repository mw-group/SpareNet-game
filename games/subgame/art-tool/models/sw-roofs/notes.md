# Stone slate roofs

All 16 GLBs use one unmodified 1024 x 1024 JPEG. I extracted each image buffer view and compared it byte for byte with `refs/gate.jpg`. The SHA-256 of the original and all 16 copies is

`0e32193997fe21b382f0e7b2c615ef5570dd50a695a4e665d09f26182616df03`

Each file contains one mesh named `hard` and one material named `set`. Shell counts use shared geometric edges after welding UV and normal splits. Tone is the area-weighted mean of the RGB channels, including undersides.

| Part | Triangles, near / far | Shells, near / far | Tone, near / far |
| --- | ---: | ---: | ---: |
| sw-roof-slates-a | 64 / 6 | 1 / 1 | 92 / 90 |
| sw-roof-slates-b | 63 / 6 | 1 / 1 | 93 / 93 |
| sw-roof-slates-gone | 83 / 6 | 5 / 1 | 83 / 90 |
| sw-roof-ridge | 50 / 8 | 1 / 1 | 96 / 93 |
| sw-roof-eave | 88 / 12 | 1 / 5 | 74 / 75 |
| sw-roof-verge | 39 / 6 | 1 / 1 | 62 / 67 |
| sw-roof-weight | 120 / 14 | 13 / 7 | 97 / 96 |
| sw-roof-beam | 44 / 8 | 1 / 3 | 71 / 70 |

The slate side profiles match exactly at both detail levels. I checked all nine 1 m stacking combinations for triangle crossings. The preview fits the ridge and verge ends to the gable, with a 12 cm centre sag. The walls, lining, figure and original board are presentation geometry. The sheet renderer reads the finished GLBs and uses their embedded atlas.

## Limitations

The distant net loses individual cords. Overhead, its projected area overlaps the near mesh by about 46% by intersection over union. The 85% target also fails at some end-on and grazing angles on other parts. The far eave, beam and net retain separate surfaces. The far damaged panel loses the distinct opening. The fixed atlas uses shared samples, so separate 8 px gutters are not universal.

Rebuild with `node blender.mjs make.py`, then run `python3 sheet.py` in this folder.
