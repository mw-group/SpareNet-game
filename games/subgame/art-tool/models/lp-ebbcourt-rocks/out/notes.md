# Low tide

Seven static meshes, one **1024 × 1024** JPEG. Each GLB embeds identical bytes in its Base Color slot. All light, grain, tide marks and small relief are painted into that image.

## Export check

The build read back all seven GLBs and compared each with its namesake in refs. Every object name, mesh name and material name matched. Each origin is (0, 0, 0) in both files, with identity transforms. The last column gives the largest dimension change on any axis.

| File | Triangles / limit | Shells | Object | Mesh | Material | Change |
|---|---:|---:|---|---|---|---:|
| rock | 360 / 400 | 1 | hard | hard | solid | 0.00000% |
| rock2 | 360 / 360 | 1 | hard | hard | solid | 0.00000% |
| rock3 | 360 / 360 | 1 | hard | hard | solid | 0.00000% |
| isle | 360 / 360 | 1 | hard | hard | solid | 0.00000% |
| isle2 | 360 / 360 | 1 | hard | hard | solid | 0.00000% |
| isle3 | 360 / 360 | 1 | hard | hard | solid | 0.00000% |
| dune | 1152 / 1160 | 1 | hard-light | hard | lit_shine | 0.00000% |

### Reference and export bounds

Both files in each pair have the same minimum and maximum corners, shown once below in Blender X, Y, Z metres. The models face −Y. The sandbank keeps its submerged datum and the two original light tags.

| File | Min / max | Width × depth × height |
|---|---|---|
| rock | (-1.8625, -1.1440, -0.4164) / (1.9290, 1.4487, 1.5470) | 3.7915 × 2.5927 × 1.9634 |
| rock2 | (-3.7768, -2.0800, -1.3504) / (3.8008, 2.6892, 5.8962) | 7.5776 × 4.7692 × 7.2466 |
| rock3 | (-2.3755, -1.3520, -0.5740) / (2.4866, 1.7635, 2.1771) | 4.8621 × 3.1155 × 2.7511 |
| isle | (-10.1670, -5.1656, -1.9842) / (11.2932, 6.9272, 6.4669) | 21.4602 × 12.0928 × 8.4511 |
| isle2 | (-12.5084, -6.0843, -2.8559) / (13.9516, 8.1329, 10.0575) | 26.4599 × 14.2172 × 12.9134 |
| isle3 | (-12.3621, -6.0974, -2.3550) / (13.9571, 8.1622, 7.4257) | 26.3192 × 14.2596 × 9.7807 |
| dune | (-41.1600, -21.0000, -1.0960) / (41.1600, 21.0000, -0.0600) | 82.3200 × 42.0000 × 1.0360 |

The audit welded coincident positions for the shell count. It checked closed edges, winding, intersections, 5 mm clearance between disjoint like-facing faces, normals, UVs and the absence of vertex colours. Every chart has positive area. The 14 UV islands use 82.9% of the image, with 12.4 pixels minimum separation. Each submerged underside has a small separate chart.

JPEG SHA-256 `3c8b7afaf98414e1722e3d242022788a5dd51a17664bd1b7b4db8143ddf75c6c`

## Art notes

I used one sculpt per numbered family. The near rocks lean left at the crown, and the lower island ridges climb to the right. The little shell ribs soften first at distance. The same clefts remain visible across the three variants of each family.

Run `node blender.mjs make.py` here to rebuild. Use `node blender.mjs make.py refs` for the original turnarounds.
