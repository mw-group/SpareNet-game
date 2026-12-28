# Tallow Street

Blender 5.1 · metre units · glTF +Y up · unlit Base Color · one 1024 × 1024 JPEG, quality 97, 4∶4∶4. The same UV regions and 12-pixel gutters serve every file.

## Export checks

The script read back both GLBs for every pair. It compared the object names, mesh data names, assigned materials, node transforms, and all six bounds measured from the vertex buffers. Boxes below are in glTF X, Y, Z order. Shells are connected components within each object after welding identical positions across UV and normal splits.

| File | Triangles / limit | Shells | Objects → materials | Mesh names | Origin | Largest box error |
|---|---:|---:|---|---|---|---:|
| p-barrel.glb | 1,276 / 1,280 | 1 | `hard` → `solid` | `hard` ✓ | matched | 0.0000 mm |
| p-crate.glb | 1,544 / 1,660 | 1 | `hard` → `solid` | `hard` ✓ | matched | 0.0000 mm |
| p-cart.glb | 3,600 / 3,620 | 7 | `soft` → `wax`<br>`hard` → `solid` | `soft`, `hard` ✓ | matched | 0.0000 mm |
| p-bench.glb | 590 / 660 | 11 | `hard` → `solid` | `hard` ✓ | matched | 0.0000 mm |
| p-table.glb | 1,880 / 1,910 | 6 | `soft` → `wax`<br>`hard` → `solid`<br>`hard-light` → `lit_shine` | `soft`, `hard`, `hard.001` ✓ | matched | 0.0000 mm |
| p-bed.glb | 1,236 / 1,240 | 21 | `soft` → `wax`<br>`hard` → `solid` | `soft`, `hard` ✓ | matched | 0.0000 mm |
| p-well.glb | 1,398 / 3,010 | 1 | `hard` → `solid` | `hard` ✓ | matched | 0.0000 mm |
| p-tree.glb | 500 / 540 | 1 | `soft` → `wax` | `soft` ✓ | matched | 0.0000 mm |
| p-lamppost.glb | 430 / 640 | 5 | `hard` → `solid`<br>`hard-light` → `lit_shine` | `hard`, `hard.001` ✓ | matched | 0.0000 mm |

**12,454 triangles total.** Each file contains the same 927,854-byte JPEG. Its SHA-256 digest is `4cbc4f016a9e36cec9802f375177570d06152331aed8890ce45ca223a0f522fc`.

All object transforms are identity. The offset lamppost, rearward bench, and buried tree roots retain the original placement. The table flame and lamp glass use `hard-light` with `lit_shine`.

## Measured bounds in metres

| File | Reference min to max | Export min to max |
|---|---|---|
| p-barrel.glb | (-0.5535, 0.0000, -0.5620) to (0.5535, 1.0600, 0.5620) | (-0.5535, 0.0000, -0.5620) to (0.5535, 1.0600, 0.5620) |
| p-crate.glb | (-0.7150, -0.0000, -0.7150) to (0.7150, 1.1049, 0.7150) | (-0.7150, -0.0000, -0.7150) to (0.7150, 1.1049, 0.7150) |
| p-cart.glb | (-0.8700, 0.0169, -0.9250) to (0.8700, 1.2992, 1.4167) | (-0.8700, 0.0169, -0.9250) to (0.8700, 1.2992, 1.4167) |
| p-bench.glb | (-0.9200, 0.0047, -0.6890) to (0.9200, 1.0077, 0.1493) | (-0.9200, 0.0047, -0.6890) to (0.9200, 1.0077, 0.1493) |
| p-table.glb | (-0.8131, 0.0000, -0.5483) to (0.8135, 1.1970, 0.5488) | (-0.8131, 0.0000, -0.5483) to (0.8135, 1.1970, 0.5488) |
| p-bed.glb | (-0.7788, 0.0000, -0.9850) to (0.7800, 1.1900, 0.9850) | (-0.7788, 0.0000, -0.9850) to (0.7800, 1.1900, 0.9850) |
| p-well.glb | (-1.0300, 0.0096, -1.0300) to (1.0300, 1.0800, 1.0300) | (-1.0300, 0.0096, -1.0300) to (1.0300, 1.0800, 1.0300) |
| p-tree.glb | (-1.3492, -0.2705, -0.4595) to (1.3104, 4.3796, 0.7488) | (-1.3492, -0.2705, -0.4595) to (1.3104, 4.3796, 0.7488) |
| p-lamppost.glb | (0.5080, 0.0000, 0.5500) to (1.0920, 3.6400, 1.0500) | (0.5080, 0.0000, 0.5500) to (1.0920, 3.6400, 1.0500) |

## Art review

The sack weave and the bark at the forks get soft up close. The quilt is a two-sided drape and its hem still looks angular from the side. Repeated grain and metal highlights are visible on the shared trims.

The sheet uses unlit renders of the exported files. Display scales vary. Background and contact shadows belong to the sheet only.
