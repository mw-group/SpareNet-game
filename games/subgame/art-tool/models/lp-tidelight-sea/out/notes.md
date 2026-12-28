# Tidelight sea

All seven files embed the same 1024 × 1024 JPEG at quality 98, with 10 px gutters between atlas regions. Mirrored parts, fabric backs and repeated trim reuse painted areas. The build compared every embedded image byte for byte.

## Export check

I compared the exported positions and node transforms against each original GLB. All object names, mesh names, material assignments, individual bounds and origins match exactly. Coordinates below are glTF X, Y, Z in metres, with +Y up. Each error column gives the largest absolute difference from the reference.

| File | Triangles / cap | Shells | Object / mesh / material | Minimum XYZ | Maximum XYZ | Box error | Origin error |
|---|---:|---:|---|---|---|---:|---:|
| boat0 | 3522 / 3680 | 3 | hard/hard/solid | -1.0063, 0.075, -3.0266 | 1.0063, 1.18, 3 | 0 | 0 |
| boat1 | 3522 / 3680 | 3 | hard/hard/solid | -1.0063, 0.075, -3.0266 | 1.0063, 1.18, 3 | 0 | 0 |
| buoy | 736 / 760 | 1 | hard/hard/solid<br>hard-light/hard.001/lit_shine | -0.8677, -0.4, -0.89 | 0.8677, 2.11, 0.89 | 0 | 0 |
| sail | 702 / 720 | 1 | soft/soft/wax<br>hard/hard/solid | -0.7975, -0.2092, -2.0735 | 0.7689, 5.62, 2.1149 | 0 | 0 |
| shell | 522 / 550 | 2 | soft/soft/present_shine | -0.6457, -0.5268, -0.2383 | 0.6336, 0.6893, 0.1015 | 0 | 0 |
| kite | 556 / 660 | 1 | hard/hard/present_shine | -0.6627, -1.5182, -0.1459 | 0.6627, 0.8, 0.0228 | 0 | 0 |
| kiteBig | 476 / 570 | 1 | hard/hard/present_shine | -1.2857, -2.6982, -0.2917 | 1.2857, 1.55, 0.0475 | 0 | 0 |

Shell counts use connected surfaces after joining identical positions across UV and material seams. The two life rings and the pearl are separate pieces. The buoy lens and sail mast meet their adjoining objects on shared boundaries. Each of those two files has two mesh objects.

All shells closed with consistent winding. No intersections or same-facing clearances below 5 mm were found between nonadjacent triangles. The shortest edge measured 12.0 mm. Normals and UVs are present throughout. The running decks sit at the original plank height of 1.095 m.

## Art review

The shell lip still looks angular close up. At 30 m the kite stitching fades first, but the compass and green panels remain legible. I checked at approximate screen sizes in Blender. The game's actual camera and mipmaps may differ.

Run `node blender.mjs make.py` from the project directory to regenerate the set, this report and the unlit sheet.
