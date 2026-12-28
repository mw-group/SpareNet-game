# hall0

19,764 triangles of 20,920. Both materials use the same embedded 2048 × 2048 JPEG in Base Color. The atlas has 10 px between packed regions. Repeated parts reuse their UVs.

## Export compared with refs/hall0.glb

The script read both GLBs. Object, mesh and material names and assignments match. The 136 loose shells below are connected components after joining identical positions per mesh to ignore UV and normal splits.

| Object | Mesh | Material | Old triangles | New triangles | New shells |
|---|---|---|---:|---:|---:|
| hard | hard | solid | 13,786 | 17,076 | 88 |
| hard-light | hard.001 | lit_shine | 2,304 | 2,688 | 48 |

The bounds below are in metres in glTF XYZ, with Y up. Both files have identity node transforms and origins at (0, 0, 0). The approach is at negative Z and the pins at positive Z.

| Object | Minimum in both files | Maximum in both files | Largest change in mm |
|---|---|---|---:|
| hard | (-4.600000, -0.331000, -8.995000) | (4.600000, 3.747733, 24.250000) | 0.0002 |
| hard-light | (-2.850000, 2.651875, 0.875000) | (2.850000, 2.926875, 20.525000) | 0.0000 |

Checks passed for deck height, lane lip and pit landmarks, all 48 lamp bounds, UVs and normals. The GLB has no vertex colours, cameras, lights, skins, morphs, animation or Draco. The centre is left open for the separate lane as in the reference.

## Art review

The finger holes are painted and look shallow at grazing angles. The approach boards soften in extreme close-ups. I kept the floor open underneath since the player sees it from above.

Rebuild with `node blender.mjs make.py`. The built-in image tool supplied the concept and oak grain. Their prompts are in `concept.txt`.
