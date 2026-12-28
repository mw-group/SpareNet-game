# Island village props

Every GLB embeds the same 1024 × 1024 JPEG. The build compared all nine images byte for byte. Repeated details share the same painted trims, with 12 pixels between separate atlas regions.

SHA-256  `ca09a41f915ad1a09ecab45a5612551f3623a9368007161b7d139631f418356b`

## Export checks

The script read the finished GLBs and their references. Mesh and node names, material assignments and identity transforms match. Shells are counted by connected positions within each object after joining UV and normal splits. A plus sign separates the solid and glowing objects.

| Model | Triangles / limit | Shells | Mesh / material | Origin |
|---|---:|---:|---|---|
| bell | 1094 / 1100 | 1 | `hard` / `solid` | Match |
| bench | 492 / 510 | 1 | `hard` / `solid` | Match |
| board | 306 / 350 | 1 | `hard` / `solid` | Match |
| lamp | 344 / 350 | 2 + 1 | `hard` / `solid` + `hard-light` / `lit_shine` | Match |
| pump | 750 / 760 | 1 | `hard` / `solid` | Match |
| vane | 384 / 400 | 1 | `hard` / `solid` | Match |
| well0 | 572 / 610 | 2 | `hard` / `solid` | Match |
| well1 | 1380 / 1400 | 4 + 1 | `hard` / `solid` + `hard-light` / `lit_shine` | Match |
| cloud | 544 / 550 | 1 | `soft` / `wax` | Match |

## Reference and export bounds

Each pair shares the bounds below. Coordinates are Blender XYZ in metres, with the front along −Y. The error is the largest difference across all six box planes. The hanging bell, spinning vane and cloud retain their original pivots.

| Model | Minimum | Maximum | Max error |
|---|---|---|---:|
| bell | (-0.6201, -0.6201, -1.4199) | (0.6201, 0.6201, 0.0474) | 0.0000 mm |
| bench | (-0.7500, -0.2300, 0.0000) | (0.7500, 0.3311, 0.9492) | 0.0000 mm |
| board | (-0.8999, -0.2495, -0.0498) | (0.8999, 0.2495, 1.7119) | 0.0000 mm |
| lamp | (-0.2378, -0.2500, 0.0000) | (0.2378, 0.2500, 2.3198) | 0.0000 mm |
| pump | (-0.6714, -0.6792, -0.0117) | (0.6714, 1.2002, 3.5698) | 0.0000 mm |
| vane | (-1.0010, -0.1001, -1.0498) | (1.0010, 0.0601, 1.0498) | 0.0000 mm |
| well0 | (-0.7881, -0.7773, -0.0415) | (1.0229, 0.7817, 0.3291) | 0.0000 mm |
| well1 | (-0.8750, -0.7837, -0.0107) | (0.8750, 0.7910, 2.1992) | 0.0000 mm |
| cloud | (-1.4961, -0.7764, -0.5405) | (1.5234, 0.7695, 0.7856) | 0.0000 mm |

## Art review

I would soften the cloud’s edge-on facets and vary the repeated stone grain more in close-ups. At game distance the smallest brass pins fade first.

The previews use flat texture shading. The soft ground shadows belong to the sheet. The pump and vane remain separate files.

Rebuild and check from this directory with `node blender.mjs make.py -- audit`.
