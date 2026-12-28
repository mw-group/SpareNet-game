# Tidelight causeway

Every file embeds the same 1024 × 1024 JPEG. I checked the bytes against the source atlas. Repeated stones, carvings and lights reuse UV regions. Each region has six pixels of edge padding, giving twelve pixels between regions.

| File | Triangles / limit | Joined shells | Object / material × shells |
|---|---:|---:|---|
| road0 | 2216 / 2380 | 1 | `soft` / `wax` × 7, `hard` / `solid` × 1 |
| road1 | 2264 / 2320 | 1 | `soft` / `wax` × 10, `hard` / `solid` × 1 |
| road2 | 2322 / 2430 | 1 | `soft` / `wax` × 9, `hard` / `solid` × 1 |
| roadHole | 1656 / 1760 | 2 | `hard` / `solid` × 2 |
| post | 770 / 780 | 1 | `hard` / `solid` × 3, `hard-light` / `lit_shine` × 2 |
| light | 240 / 240 | 2 | `hard-light` / `lit_shine` × 2 |

I counted connected shells by position, welding UV and normal splits. The third column also joins shared edges across objects. The three rigid sections of the post join through the two lanterns. The gap has two banks. The crystal and its halo are separate.

## Reference comparison

All six exports match the reference object names, mesh data names, material assignments and transforms. Every object in both sets has origin (0, 0, 0), identity rotation and unit scale. Bounds use glTF X, Y up, Z in metres, with the front toward +Z. The last two columns give the largest change in any dimension for the file and for any individual object.

| File | Reference min to max | Export min to max | File | Object |
|---|---|---|---:|---:|
| road0 | (-3.785, -1.550, -4.000) to (3.785, 0.280, 4.000) | (-3.782, -1.550, -4.000) to (3.781, 0.279, 4.000) | 0.08% | 0.09% |
| road1 | (-3.781, -1.550, -4.000) to (3.780, 0.280, 4.000) | (-3.784, -1.550, -4.000) to (3.784, 0.279, 4.000) | 0.10% | 0.10% |
| road2 | (-3.783, -1.550, -4.000) to (3.784, 0.280, 4.000) | (-3.781, -1.550, -4.000) to (3.783, 0.279, 4.000) | 0.05% | 0.27% |
| roadHole | (-3.782, -1.550, -4.000) to (3.781, 0.280, 4.000) | (-3.781, -1.550, -4.000) to (3.783, 0.270, 4.000) | 0.53% | 0.53% |
| post | (-0.457, 0.000, -0.270) to (0.457, 1.830, 0.270) | (-0.457, 0.000, -0.270) to (0.457, 1.830, 0.270) | 0.06% | 0.90% |
| light | (-0.345, -0.340, -0.345) to (0.345, 0.400, 0.345) | (-0.345, -0.340, -0.345) to (0.345, 0.400, 0.345) | 0.00% | 0.00% |

The exported surfaces close at shared edges. I found no intersections between triangles without common vertices, no similarly facing disjoint triangles within 5 mm and no edges shorter than 1 cm. Each mesh carries positions, normals and UVs. Only the two lantern interiors and the floating light use `lit_shine`.

**What I would improve** — The barnacle clusters repeat on the long walls, and the halo looks angular in close-up.

Rebuild with `node blender.mjs make.py` using the saved paintings in `paint/`. The sheet uses unlit renders of the reimported GLBs. The soft shadows belong to the sheet.

JPEG SHA-256 `fab0496d959a04cf0fd9164bea4939653e664f7ee742b47efedf194bb7065fe1`
