# Tidelight · coastal scenery

Each GLB embeds the same 1024 × 1024 base-color JPEG. The export check matched all 634,356 bytes. Repeated surfaces share painted trims. A 5 px bleed around each trim gives a 10 px gutter between neighboring paints.

| File | Triangles / limit | Shells | Smallest edge | Largest size change |
|---|---:|---:|---:|---:|
| hut.glb | 2,174 / 2,180 | 1 | 36.0 mm | 0.056% |
| isle.glb | 1,160 / 1,170 | 1 | 100.1 mm | 0.008% |
| lighthouse.glb | 5,988 / 6,040 | 1 | 12.5 mm | 0.009% |
| tide.glb | 3,020 / 3,380 | 16 | 58.6 mm | 0.000% |

Shells count edge-connected surfaces after welding coincident UV and material seams, including seams across objects. Tide has one continuous breaker and 15 airborne drops. All shells are closed and outward oriented. No intersections or same-facing pairs closer than 5 mm were found between triangles without shared vertices.

## Reference comparison

The checker read the original and exported GLBs directly. Coordinates are Blender XYZ in metres. The origin and identity transforms match on every node. The reference doors face the +Y side of the buildings. I kept that orientation and the submerged extents.

| Asset | Object / mesh / material | Names | Origin in both |
|---|---|---|---|
| hut | hard / hard / solid · hard-light / hard.001 / lit_shine | match | (0, 0, 0) |
| isle | soft / soft / wax | match | (0, 0, 0) |
| lighthouse | hard / hard / solid · hard-light / hard.001 / lit_shine · soft / soft / wax | match | (0, 0, 0) |
| tide | soft / soft / wax | match | (0, 0, 0) |

| Asset | Reference min | Export min | Reference max | Export max |
|---|---|---|---|---|
| hut | -1.6856, -1.6000, -1.3104 | -1.6850, -1.6000, -1.3100 | 1.6856, 1.6300, 4.8000 | 1.6850, 1.6300, 4.7970 |
| isle | -4.3082, -3.8058, -1.5026 | -4.3080, -3.8060, -1.5030 | 4.3045, 3.7928, 5.5095 | 4.3040, 3.7930, 5.5095 |
| lighthouse | -4.4690, -4.5245, -1.7558 | -4.4690, -4.5250, -1.7560 | 4.4859, 4.7286, 16.2000 | 4.4860, 4.7290, 16.2000 |
| tide | -14.4719, -1.0358, -2.0034 | -14.4719, -1.0358, -2.0034 | 15.8212, 3.2058, 2.1305 | 15.8212, 3.2058, 2.1305 |

All files use glTF +Y up, normals and UVs. No vertex colors, cameras, lights, shape keys or Draco. The glowing panes and beacon glass use hard-light / lit_shine. The sheet uses unlit renders at independent scales, with shadows on the background only.

## Remaining compromises

The smaller tree forks look angular up close. The foam curls repeat along the breaker, and the two ends are simpler than its face.

Rebuild from the project folder with `node blender.mjs make.py`. The script uses Blender 5.1 and the installed Python 3 with NumPy and Pillow.
