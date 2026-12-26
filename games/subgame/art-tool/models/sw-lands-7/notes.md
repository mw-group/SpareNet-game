# Dropfields · Far forms

| File | Triangles | Shells | Max. bounds or size error | Mean brightness change |
| --- | ---: | ---: | ---: | ---: |
| `sw-chairs-far.glb` | 32 | 4 | 0.00 mm | +1.2% |
| `sw-crest-a-far.glb` | 38 | 4 | 0.52 mm | -3.2% |
| `sw-crest-b-far.glb` | 38 | 4 | 0.85 mm | -0.8% |

Shells are counted by shared positions across UV seams. Bounds include each piece below ground. Brightness compares unlit sRGB luma across eight views, 45° apart.

## Shared atlas

Each `hard` mesh uses one unlit `set` material. The 1024 × 1024 JPEG is unchanged (487,018 bytes). Repeated parts reuse the original atlas regions.

SHA-256 of the source and JPEG bytes extracted from each GLB

```
3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b  refs/drop.jpg
3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b  sw-chairs-far.glb  image 0
3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b  sw-crest-a-far.glb  image 0
3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b  sw-crest-b-far.glb  image 0
```

## Compromises

The row uses a single double-sided triangle per leg to keep all four feet on each chair within 32 triangles. These meet the seat at points and can thin out edge-on. Folded backs and spindles also use open surfaces instead of paired skins 3 cm apart. The headboard finials and clock cornice lose some shape.
