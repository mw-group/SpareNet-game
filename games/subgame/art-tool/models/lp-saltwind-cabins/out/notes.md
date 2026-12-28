# Island mail cockpits

| Asset | Triangles / limit | Loose shells | Largest size change on any axis | Shortest edge | Clearance |
| --- | ---: | ---: | ---: | ---: | ---: |
| in-clover | 876 / 890 | 3 | 0.0000% | 15.0 mm | 13.0 mm |
| in-pepper | 812 / 840 | 3 | 0.0000% | 15.0 mm | 12.2 mm |
| in-walnut | 1064 / 1070 | 3 | 0.0000% | 15.0 mm | 13.2 mm |

## Export checks

I read the original and exported GLBs back from disk. For each pair, the single object and mesh are both named `hull`, the material is `solid`, and the transform is identity at (0, 0, 0). The nose points toward Blender −Y, or +Z in the Y-up GLB. The reference origin stays at the pilot.

Bounds below give the minimum and maximum in GLB metres, ordered X, Y, Z.

| Asset | Reference | Export |
| --- | --- | --- |
| in-clover | (-5.20020, -0.77588, -0.60010) to (5.20020, 0.69922, 2.00000) | (-5.20020, -0.77588, -0.60010) to (5.20020, 0.69922, 2.00000) |
| in-pepper | (-4.20020, -0.99561, -0.79980) to (4.20020, 0.39600, 2.39990) | (-4.20020, -0.99561, -0.79980) to (4.20020, 0.39600, 2.39990) |
| in-walnut | (-9.00000, -0.81592, -2.45020) to (9.00000, 0.96338, 1.29980) | (-9.00000, -0.81592, -2.45020) to (9.00000, 0.96338, 1.29980) |

Each file embeds the same 1024 × 1024 RGB JPEG at quality 97 in the unlit base colour slot. Shared and mirrored parts reuse their UVs. Atlas cells have six pixels of bleed per side, giving 12 pixels between adjacent designs.

`002e012126b2f1418fd15e1576bc605e5321cfd744c7df7de93e28ffebcdab37` (SHA-256 of the JPEG)

The cockpit, hood and windscreen frame form one shell. Each wing forms another, including Clover’s brace or Walnut’s engine. The open viewing gaps follow the references. The geometric edge check welds identical positions across UV splits. All edges have two opposing uses. Clearance is the smallest measured distance between triangles without shared vertices. Blender found no intersections between such triangles. The meshes include normals and UVs, with no vertex colours, shape keys, cameras, lights or Draco.

## Finish

I would like a smoother outline on the back of Walnut’s engine pods. The smallest brass fittings soften at very close range. I used the same five instruments and map pocket in all three cabins.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The built-in image tool supplied the artwork in `concept.png` and `doors.png`. The original prompts are in `concept-prompt.txt` and `doors-prompt.txt`. The script uses the local Python 3 with Pillow and NumPy to bake the atlas and lay out the sheet. Blender builds the meshes, exports, reopens and renders them in flat texture mode. Use `node blender.mjs make.py -- refs` for the original views.
