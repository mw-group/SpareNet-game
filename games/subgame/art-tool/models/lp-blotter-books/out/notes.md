# Blotter  /  Writing desk

6,140 triangles across nine static meshes. Each GLB embeds the same **1024 × 1024 RGB JPEG** in Base Color. The map includes painted shading. The scene uses metres with the front towards Blender −Y. All views use unlit colour.

## Export checks

I read back the exported GLBs and compared them with their counterparts in `refs/`. All nine use one node and mesh named `hard`, one material named `solid` and the original identity transform at (0, 0, 0). The box columns give the shared reference and export bounds in glTF XYZ metres, with +Y up. The error column is the largest absolute change across the six bounds.

| File | Triangles / cap | Shells | Minimum XYZ | Maximum XYZ | Max error (m) | Names / origin |
| --- | ---: | ---: | --- | --- | ---: | --- |
| bookpile.glb | 912 / 940 | 1 | -14.124, 0.000, -10.413 | 14.124, 11.600, 10.458 | 0.000000 | match |
| bookrow.glb | 736 / 830 | 8 | -15.500, -0.054, -9.100 | 18.261, 26.150, 9.110 | 0.000000 | match |
| notes.glb | 286 / 320 | 1 | -5.253, 0.050, -5.253 | 5.253, 4.655, 5.253 | 0.000000 | match |
| notes2.glb | 286 / 320 | 1 | -5.253, 0.050, -5.253 | 5.253, 4.655, 5.253 | 0.000000 | match |
| envelope.glb | 220 / 220 | 1 | -12.500, 0.000, -8.500 | 12.500, 1.050, 8.500 | 0.000000 | match |
| calc.glb | 1180 / 1270 | 1 | -6.500, 0.000, -10.000 | 6.500, 2.550, 10.000 | 0.000000 | match |
| keyboard.glb | 1004 / 1020 | 1 | -23.000, 0.000, -8.500 | 23.720, 2.250, 8.500 | 0.000000 | match |
| phone.glb | 276 / 310 | 1 | -6.300, 0.000, -12.500 | 6.300, 1.330, 12.500 | 0.000000 | match |
| globe.glb | 1240 / 1250 | 2 | -10.833, 0.000, -11.000 | 13.229, 31.113, 11.000 | 0.000000 | match |

Shells count connected surfaces after welding coincident positions across UV and normal splits. The pile is joined at the cover contacts. The upright volumes are separate. The globe and its stand are separate shells. Both note pads have identical geometry.

Every shell is closed with consistent winding. The files contain positions, normals and UVs. All nine copies of the JPEG match byte for byte. Distinct painted regions have 10 pixels of separation. Repeated surfaces reuse the same UVs.

## Finish notes

The globe has a slightly faceted outline close up. At 80 m the keyboard legends and small spine numerals lose clarity first. The large colour groups and silhouettes still read.

Rebuild from the project folder with `node blender.mjs make.py`.
