# The weighing gate · Stone slate eaves

| GLB | Triangles | Closed shells | Embedded JPEG |
|---|---:|---:|---|
| sw-roof-edge-a | 130 | 1 | 1024 × 1024 |
| sw-roof-edge-a-far | 14 | 1 | 1024 × 1024 |
| sw-roof-edge-b | 130 | 1 | 1024 × 1024 |
| sw-roof-edge-b-far | 14 | 1 | 1024 × 1024 |
| sw-roof-hang | 90 | 1 | 1024 × 1024 |
| sw-roof-hang-far | 10 | 1 | 1024 × 1024 |

Each GLB contains one mesh `hard` and one material `set`. The JPEG extracted from **each of the six GLBs** matched all 436,116 bytes of `refs/gate.jpg`. The source and all six extractions had SHA-256 `0e32193997fe21b382f0e7b2c615ef5570dd50a695a4e665d09f26182616df03`.

## What still shows

The far silhouettes miss the 85% target. The short beam heads merge, and the net loses the openings between strands. The change is visible at the corners of the 45 m comparison. These are projected intersections divided by unions, measured on the individual GLBs.

| Near vs far | Front | Side | Above |
|---|---:|---:|---:|
| Edge A | 81.9% | 59.7% | 88.4% |
| Edge B | 75.6% | 61.9% | 88.8% |
| Hang | 42.5% | 52.8% | 56.8% |

The heads taper into the soffit. The rear batten shares the step at the gaps, and some upper stones span more than 1 m. Repeated timber, rope and shadow samples share atlas space, so the 8 px island spacing is not universal.

## Rebuild

Run `node blender.mjs make.py`, then `python3 make.py sheet` and `python3 verify.py` from the project folder. The unlit software renderer reads the exported GLBs and the supplied slate courses. The rock wall, framing and figure belong to the sheet only.
