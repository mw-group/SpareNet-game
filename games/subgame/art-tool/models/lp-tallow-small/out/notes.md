# Tallow · Pickup and street props

All four GLBs embed the same byte-identical 1024 × 1024 JPEG in Base Color. The unlit materials share one UV layout. Distinct painted regions have 12 px of separation. Matching details reuse the same pixels.

| GLB | Triangles / limit | Closed shells | Loose shells by object | Shortest edge |
|---|---:|---:|---|---:|
| p-heal | 908 / 930 | 1 | soft 1, hard 2, hard-light 1 | 11.21 mm |
| p-key | 868 / 890 | 1 | hard 1, hard-light 1 | 10.48 mm |
| p-lantern | 428 / 440 | 1 | hard 1, hard-light 6 | 11.00 mm |
| p-note | 598 / 610 | 1 | soft 1, hard 1, hard-light 1 | 10.15 mm |

2,802 triangles in total. Shell counts weld identical positions across UV seams. The six lantern panes meet the frame at their edges. All four complete surfaces are watertight, with no intersections found between non-adjacent triangles.

## Reference comparison

The check reads positions and node transforms directly from both GLBs. Bounds below are shared by the original and replacement, in metres with glTF +Y up. The last column checks the object names, mesh data names, material assignments and origin.

| File | Minimum XYZ | Maximum XYZ | Largest size change | Names and origin |
|---|---|---|---:|---|
| p-heal | -0.14353 0.00000 -0.14683 | 0.15092 0.35995 0.15000 | 0.00000% | Match |
| p-key | -0.12912 0.10000 -0.03195 | 0.12912 0.64157 0.03400 | 0.00000% | Match |
| p-lantern | -0.17321 2.42000 -0.20000 | 0.17321 3.40000 0.20000 | 0.00000% | Match |
| p-note | -0.20000 0.00000 -0.12000 | 0.20000 0.84993 0.22000 | 0.00000% | Match |

Every node retains its identity transform at (0, 0, 0). The key starts 0.1 m up and the lantern 2.42 m up. The writing still faces Blender +Y.

All four keep `hard` → `hard` → `solid` and `hard-light` → `hard.001` → `lit_shine` (object → mesh → material). The jar and notice also keep `soft` → `soft` → `wax`.

## Art review

The wax tips still show a few facets at arm’s length. The lantern flame is painted into the glass, so it stays fixed as the player walks past. The lettering is decorative.

Rebuild with `node blender.mjs make.py`. The source paintings are `swatches.png` and `finishes.png`.
