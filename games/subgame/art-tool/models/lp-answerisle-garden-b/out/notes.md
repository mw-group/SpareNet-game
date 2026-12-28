# Island garden

All six files use the same embedded 1024 × 1024 base colour JPEG (quality 98, 4:4:4). Reused details share UVs. Packed regions have at least 10 px between them.

## Export checks

The dimensions below are width × height × depth in metres, in glTF coordinates. The last column compares all six sides of each file’s bounding box with its reference. All mesh, object and material names match. All origins match at (0, 0, 0) with identity transforms.

| File | Tris / limit | Shells | Mesh → material | Dimensions | Max difference |
|---|---:|---:|---|---|---:|
| x-pinwheels.glb | 1592 / 1620 | 4 | `hard` → `solid` | 2.1265 × 1.5669 × 0.1465 | 0.0001 mm |
| x-pond.glb | 1304 / 1310 | 5 | `hard` → `solid`<br>`hard-light` → `lit_shine` | 2.6216 × 0.8853 × 2.0093 | 0.0001 mm |
| x-scarecrow.glb | 876 / 900 | 1 | `hard` → `solid` | 1.5332 × 1.9897 × 0.8398 | 0.0000 mm |
| x-signpost.glb | 724 / 910 | 1 | `hard` → `solid` | 1.7803 × 2.0010 × 0.2197 | 0.0000 mm |
| x-swing.glb | 500 / 500 | 1 | `hard` → `solid` | 2.4170 × 2.2441 × 1.1118 | 0.0000 mm |
| x-telescope.glb | 338 / 340 | 1 | `hard` → `solid` | 0.7041 × 1.6221 × 1.2671 | 0.0000 mm |

Shells are counted per object after welding UV splits. Each pinwheel has its own stake. The pond has four solid shells (rim and three pads) and one water surface. The water meets their edges without hidden faces. The buried bottom of the rim is open.

The GLBs contain normals and UVs with no vertex colours, cameras, lights, shape keys or Draco. No same-facing triangles without shared vertices were found within 5 mm.

## Art review

The brim still partly hides the scarecrow’s eyes at steep angles. The swing flowers and telescope rim look faceted in close-up.

## Rebuild

Run `node blender.mjs make.py` from the project folder. The sheet uses unlit renders of the reimported GLBs. Contact shadows belong to the sheet only.

Shared JPEG SHA-256 `ff86a37bd2e1367ebaed09c607f186b2d1bbc1d4a13ff1b5272aa139fbf74411`
