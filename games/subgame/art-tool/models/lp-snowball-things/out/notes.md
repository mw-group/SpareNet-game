# Snow village · GLB checks

The script compared every export with its namesake in `refs/`. The object names, mesh names and material assignments match. A parenthesis gives the mesh name when it differs from the object name. Boxes use glTF XYZ in metres, with Y up. The error column gives the largest change among the six box limits. Every node has the original identity transform and origin (0, 0, 0).

| File | Triangles / cap | Shells | Object → material | Minimum XYZ | Maximum XYZ | Error mm | Origin |
|---|---:|---:|---|---|---|---:|---|
| bell | 1134 / 1140 | 1 | `hard` → `all_shine` | -0.423 -0.420 -0.430 | 0.423 0.514 0.430 | 0.000 | same |
| goldBell | 1234 / 1290 | 2 | `hard` → `all_shine` | -0.423 -0.420 -0.430 | 0.423 1.041 0.430 | 0.000 | same |
| ball | 4976 / 6840 | 1 | `ball` → `snow`, `hard` → `solid` | -1.007 -0.998 -1.035 | 1.015 1.027 1.023 | 0.000 | same |
| head | 2666 / 2740 | 1 | `soft` → `wax`, `hard` → `solid` | -0.930 -1.031 -1.425 | 0.940 2.341 0.940 | 0.000 | same |
| pine | 984 / 990 | 1 | `soft` → `wax` | -2.054 -0.804 -2.055 | 2.035 5.290 2.064 | 0.000 | same |
| rock | 640 / 730 | 1 | `soft` → `wax` | -0.964 -0.498 -0.846 | 1.040 1.444 0.835 | 0.000 | same |
| twig | 360 / 360 | 1 | `soft` → `wax` | -0.352 -0.075 -0.129 | 0.333 1.744 0.131 | 0.000 | same |
| house0 | 2212 / 2230 | 1 | `soft` → `wax`, `hard` → `solid`, `hard-light` (`hard.001`) → `lit_shine` | -2.948 -0.600 -2.820 | 2.948 5.691 2.639 | 0.000 | same |
| house1 | 2212 / 2230 | 1 | `soft` → `wax`, `hard` → `solid`, `hard-light` (`hard.001`) → `lit_shine` | -2.948 -0.600 -2.820 | 2.948 5.691 2.639 | 0.000 | same |

Shells count connected surfaces across matching positions, including object and UV boundaries. The second shell on `goldBell` is the floating star. Each combined surface has paired edges and outward winding. The exported triangles passed the intersection and 5 mm clearance tests for nonadjacent, similarly facing faces.

All nine contain the same **1024 × 1024 JPEG** byte for byte. The atlas reuses paint for repeated parts with at least 10 pixels between distinct patches. Materials use unlit base colour, normals and one UV set. The atlas SHA-256 is `91ff875b8bfce7d6353d884a671bbb8608085b1c94451b7293e3a1fe85377b15`.

The head and doors face glTF −Z (Blender +Y) as in the references. This preserves the game orientation where it conflicts with the general −Y instruction.

**Art review**  
The upper pine boughs are still angular up close. At 40 m the bow stitching and the smallest bits of debris on the snowball largely disappear.

**Rebuild**  
Run `node blender.mjs make.py` in this directory with the supplied Blender wrapper and existing Python 3, NumPy and Pillow. The build regenerates the atlas, meshes, unlit review renders, sheet and this report. The sheet frames each asset separately. Its ground shadows are for presentation only.
