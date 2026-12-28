# Tallow · Candlemakers’ Chapel

All eight GLBs embed one byte-identical 1024 × 1024 RGB JPEG (711,337 bytes, quality 96, 4:4:4). The unlit materials share painted panels and trim strips with 10 px between atlas regions. Only the base colour is textured.

## Export checks

The build compares the saved GLBs with `refs/`. Error is the largest dimension change across XYZ, measured for the file and for each named part. Shells follow the object order below. Joining exact positions across materials leaves two opposite uses per edge.

| Model | Triangles / limit | Shells by part | Joined shells | File error | Part error | Names and origin |
|---|---:|---:|---:|---:|---:|---|
| p-altar | 1,540 / 1,750 | 5 (2 + 1 + 2) | 3 | 0.00000% | 1.89% | pass |
| p-bell | 2,960 / 2,970 | 3 (1 + 2) | 1 | 0.00000% | 1.81% | pass |
| p-pew | 784 / 850 | 1 (1) | 1 | 0.00000% | 0.00% | pass |
| p-tomb | 1,088 / 1,950 | 4 (1 + 1 + 2) | 3 | 0.00000% | 1.42% | pass |
| p-stone | 746 / 1,000 | 4 (3 + 1) | 1 | 0.00000% | 1.19% | pass |
| p-candle | 844 / 850 | 2 (1 + 1) | 1 | 0.00000% | 1.76% | pass |
| p-candles | 850 / 860 | 6 (1 + 5) | 6 | 0.00000% | 1.53% | pass |
| p-great | 1,036 / 1,060 | 3 (1 + 2) | 1 | 0.00000% | 1.69% | pass |

Reference and export share these min/max bounds in glTF XYZ metres, Y up. Each node keeps the reference identity transform and local origin (0, 0, 0), including the suspended bell and offset candle cluster.

| Model | Minimum | Maximum | Max shift, mm |
|---|---|---|---:|
| p-altar | -1.00000, 0.00000, -0.68600 | 1.00000, 1.72700, 0.68600 | 0.00000 |
| p-bell | -1.60000, 1.47657, -0.69751 | 1.60000, 3.40000, 0.69217 | 0.00000 |
| p-pew | -0.98000, 0.00000, -0.39787 | 0.98000, 1.09725, 0.30000 | 0.00000 |
| p-tomb | -0.75000, 0.00000, -0.99698 | 0.75000, 1.22700, 0.99698 | 0.00000 |
| p-stone | -0.75782, -0.05876, -0.34142 | 0.79906, 1.29106, 0.48100 | 0.00000 |
| p-candle | -0.43749, 0.00000, -0.46000 | 0.43749, 1.13566, 0.46000 | 0.00000 |
| p-candles | 0.36414, -0.03308, 0.38239 | 0.99874, 0.51700, 0.93714 | 0.00000 |
| p-great | -1.30000, 0.00000, -1.30000 | 1.30000, 2.52391, 1.30000 | 0.00000 |

Each entry gives the object, mesh data and material names in both files.

| Model | Object / mesh / material |
|---|---|
| p-altar | `soft / soft / wax` · `hard / hard / solid` · `hard-light / hard.001 / lit_shine` |
| p-bell | `soft / soft / wax` · `hard / hard / solid` |
| p-pew | `hard / hard / solid` |
| p-tomb | `soft / soft / wax` · `hard / hard / solid` · `hard-light / hard.001 / lit_shine` |
| p-stone | `soft / soft / wax` · `hard / hard / solid` |
| p-candle | `soft / soft / wax` · `hard / hard / solid` |
| p-candles | `soft / soft / wax` · `hard-light / hard / lit_shine` |
| p-great | `soft / soft / wax` · `hard / hard / solid` |

No non-adjacent intersections or same-facing overlaps within 5 mm appeared in the triangle and sampled normal checks. Every primitive has positions, normals, UVs and indices. No vertex colours, morphs, cameras, lights, animation or Draco.

## Art review

At 0.4 m the smallest wax drops still have angular tips and the embroidery softens. I would like more variation between the repeated pew panels and stone niches. The broad shapes read well at 20 m.

## Rebuild

Run `node blender.mjs make.py`. Blender imports the finished GLBs for unlit Cycles renders. Ground shadows appear only on the sheet. The script uses the installed Python 3, NumPy and Pillow for atlas baking, layout and checks.
