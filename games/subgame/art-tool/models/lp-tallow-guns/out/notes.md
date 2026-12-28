# Tallow · armoury

The six files use one byte-identical 1024 × 1024 JPEG in Base Color. Mirrored parts and repeated fittings share UVs. The atlas leaves 10 pixels between packed panels and extends the edge colours into those gutters.

## Export checks

The figures below come from reading both sets of GLBs. Boxes give minimum / maximum XYZ in millimetres, in glTF coordinates with Y up and +Z forward. Each reported box matches the reference to the precision shown. Size error is the largest relative change on any axis.

Shells count connected surfaces after welding coincident seam vertices. The parenthesised count keeps the solid and glow objects separate.

| File | Triangles / limit | Shells | Reference and export box | Size error | Names, materials, origin |
|---|---:|---:|---|---:|---|
| `gun-arc` | 3,638 / 3,650 | 1 (6) | (-96.0, -156.0, -87.0) / (96.0, 249.8, 431.0) | 0.000% | match |
| `gun-coach` | 1,888 / 1,890 | 1 (2) | (-66.1, -188.1, -313.6) / (66.1, 123.3, 680.0) | 0.000% | match |
| `gun-pistol` | 1,844 / 2,090 | 1 (2) | (-36.0, -164.0, -76.0) / (36.0, 112.0, 412.0) | 0.000% | match |
| `p-ammo-arc` | 672 / 680 | 1 (2) | (-136.5, 0, -140.0) / (136.5, 529.5, 140.0) | 0.000% | match |
| `p-ammo-coach` | 1,080 / 1,130 | 1 (1) | (-210.0, 5.0, -125.0) / (210.0, 310.0, 130.0) | 0.000% | match |
| `p-ammo-pistol` | 610 / 630 | 1 (1) | (-170.0, 0, -207.7) / (170.0, 340.0, 119.0) | 0.000% | match |

Each node has its original identity transform and origin (0, 0, 0). Guns retain their grip-relative offsets. The coach pack keeps its 5 mm ground clearance.

- All guns pair `gun` / `gun` / `solid` with `gun-light` / `gun.001` / `lit_shine` (node / mesh / material).
- The pickups use `hard` / `hard` / `solid`. The lantern also has `hard-light` / `hard.001` / `lit_shine`.
- All six have normals and UVs, closed edges across material seams, and no intersecting nonadjacent triangles. The shared JPEG SHA-256 is `be69dc7d95c095dffad806311c46599a6c610d5fbee7853beb7afce83b006216`.

## Artist's notes

The coil and lantern loop still show facets up close. Mirrored engravings and the repeated shell stamps are the clearest compromises for one atlas. I widened the pistol sight to keep its luminous tip legible and at least 1 cm thick.

Rebuild with `node blender.mjs make.py` from the project folder. The unlit sheet uses the exported GLBs, framed separately to show detail.
