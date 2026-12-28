# hall3

29,904 triangles of 30,070. One 2048 × 2048 JPEG is embedded as base colour. The shared atlas has 8 pixels of edge padding on each side of every swatch. The image includes the wood grain, wear, highlights and shadows.

## GLB comparison

The verifier read both binary meshes and converted the coordinates to Blender XYZ. It counted connected shells after welding identical positions to five decimal places, including the individual leaves and flowers.

| Check | refs/hall3.glb | out/hall3.glb |
| --- | --- | --- |
| Mesh object | hard | hard |
| Mesh data | hard | hard |
| Material | solid | solid |
| Origin (m) | (0.00000, 0.00000, 0.00000) | (0.00000, 0.00000, 0.00000) |
| Node transform | Identity | Identity |
| Minimum XYZ (m) | (-4.60000, -23.49500, -0.33100) | (-4.60000, -23.49500, -0.33100) |
| Maximum XYZ (m) | (4.60000, 8.99500, 4.15362) | (4.60000, 8.99500, 4.15362) |
| Size XYZ (m) | 9.20000 × 32.49000 × 4.48462 | 9.20000 × 32.49000 × 4.48462 |
| Triangles | 23,128 | 29,904 |
| Loose shells | 977 | 1,220 |

Maximum size change is 0.00000%. Both use glTF +Y up and the same orientation. The export has normals and UVs, with no vertex colours, morph targets, lights, cameras or Draco compression.

The approach is at Z = 0 m and the foul strip at Z = 0.005 m. The inner rails reach X = ±0.765 m and the pit walls X = ±0.780 m. The rear stop remains at Y = −20.40 m with its bumper at −20.36 m. The catch tray is at Z = −0.281 m. The central opening is clear as in the reference. The backdrop seen through it on the sheet is only for presentation.

## Limitations

The repeating shadows on the side walkways are most noticeable from above. The basket leaves look angular in close-up. The floor has no underside.

## Rebuild

Run `node blender.mjs make.py` in the project directory. The script calls the installed Python with NumPy and Pillow for painting and sheet layout. Blender builds the mesh, exports it and renders the reimported GLB with emission.
