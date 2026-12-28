# Island garden

All 14 files use one embedded 1024 × 1024 sRGB JPEG, quality 97. The bytes and UV layout are shared. Repeated plant parts reuse the same painted areas, with 12 px between separate atlas tiles. The ground shadows in the sheet are for presentation only.

## Export checks

The rebuild compares each GLB against its namesake in `refs/`. A match covers object and mesh `hard`, material `solid`, identity transform at the origin and all six bounding planes within 0.000001 m. Sizes below are Blender X × Y × Z, in metres. The lowest Z preserves each reference's planting offset.

| Asset | Triangles / limit | Shells | Size (m) | Lowest Z | Reference |
|---|---:|---:|---|---:|---|
| c-cucumber | 936 / 950 | 4 | 1.0645 × 1.0825 × 0.9614 | 0.0000 | match |
| c-leek | 536 / 540 | 4 | 0.9126 × 0.9126 × 0.6543 | 0.1099 | match |
| c-melon | 538 / 540 | 1 | 1.0078 × 1.0645 × 0.6890 | 0.0811 | match |
| c-mushroom | 640 / 640 | 8 | 1.0664 × 1.0205 × 0.2900 | 0.1401 | match |
| c-pea | 936 / 950 | 4 | 1.0645 × 1.0825 × 0.9614 | 0.0000 | match |
| c-pumpkin | 538 / 540 | 1 | 1.0078 × 1.0645 × 0.6890 | 0.0811 | match |
| c-radish | 864 / 870 | 4 | 0.9829 × 0.9580 × 0.4658 | 0.0801 | match |
| c-snowcabbage | 420 / 420 | 1 | 1.0811 × 1.0645 × 0.5767 | 0.0635 | match |
| c-spinach | 816 / 830 | 4 | 1.0361 × 1.0361 × 0.2520 | 0.1050 | match |
| c-strawberry | 1320 / 1340 | 4 | 1.1206 × 1.1323 × 0.2368 | 0.1030 | match |
| c-sweetpotato | 928 / 930 | 4 | 1.1514 × 1.1445 × 0.2168 | 0.0962 | match |
| c-tomato | 1432 / 1450 | 4 | 1.1172 × 1.0825 × 0.9614 | 0.0000 | match |
| sprout | 232 / 260 | 4 | 0.7598 × 0.8701 × 0.1577 | 0.1489 | match |
| young | 480 / 520 | 4 | 1.0215 × 1.0400 × 0.3174 | 0.1489 | match |

Shells are counted after joining identical positions across UV seams. Each plant is one connected shell, including each vine and its support. Each mushroom has a continuous stem and cap. The geometry checks found closed, consistently wound surfaces, no intersections between non-adjacent triangles and no same-facing pairs closer than 5 mm. All mesh edges exceed 1 cm.

The GLBs use +Y up, one unlit base colour, normals and one UV set. They have no vertex colours, shape keys, cameras, lights or Draco compression.
All 14 files also passed a fresh import into Blender 5.1.

## Art review

The cucumber ends and the tips of the climbing leaves still look angular in close-up. At the far end of the game view, the individual peas and strawberry seeds merge into highlights.

Rebuild with `node blender.mjs make.py` from the project directory.

Shared JPEG SHA-256 `ec0ca5373b23977a4a60a6e7dc89d03fda25a6554841d0a2ebf7181959d40402`
