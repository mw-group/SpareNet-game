# Blotter desk circuit

6,968 triangles across 16 files. Each embeds the same 1024 × 1024 RGB JPEG at quality 98 with 4:4:4 chroma. The atlas uses 10 px gutters and reuses UVs for repeated surfaces.

JPEG SHA-256 `a1b1a9b91983a155df650f4be6683b7c7dfcfcc744a45c48083b2ece631113f9`

## Export comparison

Checked the GLB buffers after export. The table gives glTF XYZ bounds in metres, rounded to 0.001 m. Δ is the largest change in any minimum or maximum, computed before rounding. For each row, node and mesh names, material assignments and transforms match the corresponding reference. The origin is (0, 0, 0) with identity transforms throughout. Shell counts weld positions across UV seams. All welded surfaces passed closed-edge and winding checks. Each model passed the triangle budget, intersection and 4 cm spacing tests. The spacing test uses a normal dot product above 0.90 and checks overlap projected along the mean normal.

| File | Triangles / cap | Shells | Mesh and material | Minimum XYZ | Maximum XYZ | Max Δ (m) | Origin |
|---|---:|---:|---|---|---|---:|---|
| arch.glb | 1462 / 1520 | 7 | `hard` · `solid` | (-28.650, 0.000, -8.927) | (27.071, 11.751, 8.972) | 0.000000 | match |
| gate.glb | 1528 / 1680 | 11 | `hard` · `solid` | (-10.650, -0.750, -2.200) | (10.650, 17.900, 2.200) | 0.000000 | match |
| arrow-l.glb | 174 / 180 | 2 | `hard` · `solid` | (-1.500, 0.009, -0.277) | (1.500, 3.077, 0.394) | 0.000000 | match |
| arrow-r.glb | 174 / 180 | 2 | `hard` · `solid` | (-1.500, 0.009, -0.277) | (1.500, 3.077, 0.394) | 0.000000 | match |
| stamp.glb | 144 / 160 | 1 | `hard` · `solid` | (-2.200, 0.040, -2.700) | (2.200, 0.325, 2.700) | 0.000000 | match |
| star.glb | 200 / 220 | 1 | `hard` · `solid` | (-0.567, -0.486, -0.080) | (0.567, 0.593, 0.080) | 0.000000 | match |
| sticky.glb | 272 / 280 | 1 | `hard` · `solid` | (-0.400, -0.400, -0.025) | (0.400, 0.400, 0.025) | 0.000000 | match |
| windup.glb | 430 / 460 | 1 | `hard` · `solid` | (-0.644, -0.324, -0.100) | (0.644, 0.324, 0.500) | 0.000000 | match |
| axle.glb | 704 / 710 | 1 | `axle` · `solid` | (-0.640, -0.312, -0.320) | (0.640, 0.312, 0.320) | 0.000000 | match |
| parcel.glb | 240 / 240 | 2 | `hard` · `solid` | (-0.595, 0.050, -0.595) | (0.595, 1.556, 0.595) | 0.000000 | match |
| flyer.glb | 146 / 150 | 1 | `hard` · `solid` | (-0.947, -0.380, -0.800) | (0.947, 0.130, 1.100) | 0.000000 | match |
| crane.glb | 140 / 150 | 1 | `hard` · `solid` | (-4.800, 0.000, -3.700) | (4.800, 5.800, 4.500) | 0.000000 | match |
| lens.glb | 400 / 410 | 2 | `hard` · `solid`<br>`hard-light` · `lit_shine` | (-7.918, -0.477, -15.000)<br>(-7.091, 0.900, -3.200) | (7.918, 2.477, 12.000)<br>(7.091, 1.300, 11.200) | 0.000000 | match |
| pan.glb | 318 / 320 | 1 | `hard` · `solid` | (-4.100, 0.000, -4.100) | (4.100, 1.800, 4.100) | 0.000000 | match |
| pan2.glb | 318 / 320 | 1 | `hard` · `solid` | (-4.100, 0.000, -4.100) | (4.100, 1.800, 4.100) | 0.000000 | match |
| pan3.glb | 318 / 320 | 1 | `hard` · `solid` | (-4.100, 0.000, -4.100) | (4.100, 1.800, 4.100) | 0.000000 | match |

The arch uses six bound books and a pencil. The gate has two pencil assemblies, one ruler and eight folded pennants. Each arrow has a paper sign and a pushpin. The parcel has a wrapped box and a continuous bow with both loops joined through the knot. The lens keeps its glass in the separate glowing mesh. The three pans use identical geometry. The marked sides of the arrow signs face glTF −Z as in the references. Viewed from that side, arrow-l points right on the sheet and arrow-r points left.

## Art review

At grazing angles the crane’s wing folds and the windup key’s loops still look angular. The tiny gold marks on the books disappear well before 80 m. The checkerboard and chevrons remain legible in the distance proof.

## Rebuild

From the project directory run `node blender.mjs make.py`. Blender builds and triangulates the surfaces and renders the sheet with emission. The script uses the installed Python 3 with NumPy and Pillow to paint and pack the JPEG, run the comparisons and label the sheet. Run `node blender.mjs make.py ref` for the old assets and `node blender.mjs make.py proof` for the multi-angle inspection.
