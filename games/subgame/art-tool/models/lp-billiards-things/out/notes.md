# Billiard hall

Compared the exported GLBs with the matching files in `refs/`. The mesh object and mesh data have the same name in each file. Dimensions are in glTF X, Y, Z order, in metres.

| File | Mesh and object | Material | Triangles / limit | Shells | Size | Largest box change | Origin |
|---|---|---|---:|---:|---|---:|---|
| cue-ebony.glb | cue-ebony | cue-ebony_shine | 912 / 1310 | 1 | 0.0298 × 0.0298 × 1.4600 | 0.000 mm | 0, 0, 0 |
| cue-maple.glb | cue-maple | cue-maple_shine | 912 / 1310 | 1 | 0.0298 × 0.0298 × 1.4600 | 0.000 mm | 0, 0, 0 |
| cue-plum.glb | cue-plum | cue-plum_shine | 912 / 1310 | 1 | 0.0298 × 0.0298 × 1.4600 | 0.000 mm | 0, 0, 0 |
| cue-sea.glb | cue-sea | cue-sea_shine | 912 / 1310 | 1 | 0.0298 × 0.0298 × 1.4600 | 0.000 mm | 0, 0, 0 |
| lamp.glb | lamp | lamp_shine | 5480 / 5490 | 1 | 2.0200 × 1.4050 × 0.4200 | 0.000 mm | 0, 0, 0 |

The object, mesh and material names, origins and identity transforms match all five references. Bounds agree to within 0.001 mm. The four cues start at the chalked tip and run along −Z. The lamp hangs above the origin, centred on X and Z.

- Cue bounds run from (-0.0149, -0.0149, -1.4600) to (0.0149, 0.0149, 0).
- Lamp bounds run from (-1.0100, 0.9950, -0.2100) to (1.0100, 2.4000, 0.2100).
- Each mesh is one closed shell after joining coincident UV seam vertices. The triangle checks found no open edges, inconsistent winding or intersections between non-adjacent faces.
- Each GLB contains the same 1024 × 1024 base colour JPEG, saved at quality 98. Distinct atlas regions have at least 12 px of separation. The three shades, repeated brasswork and common cue parts deliberately reuse UV space.
- JPEG SHA-256 is `58ad0fbbc97554e51f178c8dd099de443c5d854de3c32e8ee0be6fa1af97c6bb`.

## Finish

The finest gold lines on the shades soften at room distance. The three shades repeat the same painted reflections, most apparent in a straight-on view.

Rebuild with `node blender.mjs make.py` from the project folder. The sheet shows the exported textures in unlit views.
