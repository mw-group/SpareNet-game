# Windbend Road

All ten GLBs embed the same 1024 × 1024 unlit Base Color JPEG at quality 98. Each paint region has six pixels of edge extension, giving 12 pixels between regions. Repeated parts reuse UVs.

JPEG SHA-256  `065ccc264a873d38d04c5e29ea2ad5d7464df2f09d4fc7944e3982dda4a7b885`

## Reference comparison

The build rereads both files in each pair. All object and mesh names, material assignments, identity transforms and origins match. All six bounds match exactly before rounding. The table gives the common glTF bounds in metres, in X, Y, Z order with Y up.

Every file has `hard` with `solid`. A tick in the light column means both files also have `hard-light` with `lit_shine`. Shells count connected surfaces after joining matching positions across UV and material seams. The next column counts each mesh separately in the order `hard`, then `hard-light`.

| GLB | Tris / cap | Shells | Per mesh | Light | Min (m) | Max (m) | Names, origin, box |
|---|---:|---:|---|:---:|---|---|---|
| arrow-l.glb | 144 / 150 | 1 | 1 + 3 | ✓ | -1.250, -0.200, -0.065 | 1.250, 1.725, 0.110 | Match |
| arrow-r.glb | 144 / 150 | 1 | 1 + 3 | ✓ | -1.250, -0.200, -0.065 | 1.250, 1.725, 0.110 | Match |
| bollard.glb | 94 / 100 | 1 | 1 | — | -0.450, -0.200, -0.450 | 0.450, 1.000, 0.450 | Match |
| drums.glb | 252 / 260 | 3 | 3 | — | -0.360, -0.100, -0.360 | 1.110, 0.950, 1.110 | Match |
| lamp.glb | 128 / 130 | 1 | 1 + 1 | ✓ | -0.180, -0.300, -3.000 | 0.180, 7.157, 0.200 | Match |
| lantern.glb | 142 / 150 | 1 | 2 + 1 | ✓ | -0.649, -0.300, -0.750 | 0.649, 2.850, 0.750 | Match |
| paperlamp.glb | 100 / 100 | 1 | 2 + 1 | ✓ | -0.450, -0.300, -0.243 | 0.643, 3.300, 0.270 | Match |
| logs.glb | 168 / 170 | 6 | 6 | — | -1.021, 0.020, -1.600 | 1.021, 1.847, 1.600 | Match |
| pylon.glb | 228 / 230 | 1 | 1 | — | -2.350, -0.500, -0.450 | 2.350, 9.150, 1.950 | Match |
| gate.glb | 1644 / 1720 | 1 | 1 | — | -8.189, 0.030, -0.620 | 8.650, 8.200, 0.620 | Match |

The sign diffusers face glTF −Z, as in the references. Their points face −X for `arrow-l` and +X for `arrow-r`. Viewed from −Z on the sheet, the arrows consequently appear reversed relative to their filenames.

All assembled shells passed closed-edge and triangle intersection checks. Normal rays sampled on each triangle found no similarly facing surface within 4 cm. The shortest edge is 3.9 cm.

## Art review

At 150 m the streetlamp shaft is barely a pixel wide. Up close, the paper lantern’s ribbing bends across the seven-sided shade, and grain repeats on the timber stack.

Rebuild from the workspace with `node blender.mjs make.py`. The script also imports every export through Blender’s glTF importer and writes unlit turnaround and distance studies to `tmp/`.
