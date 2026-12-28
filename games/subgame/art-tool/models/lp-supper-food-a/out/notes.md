# Galley food

All ten exports use the same 1024 × 1024 sRGB JPEG at quality 99. The image occupies 626,245 bytes per file. The UV islands cover 75.7% of the atlas with 12.0 pixels of minimum separation. All light and texture are in the unlit base colour.

JPEG SHA-256 `c015940a8a6f776e9e988ef61dcefe2bf5a9d0eb05ef3d20bf8334c8e1c00599`

## Export checks

I read each GLB back and compared it to its namesake in refs. Every row marked match has the same mesh object and mesh data name `soft`, the same material `wax` and the same identity transform at the origin (0, 0, 0). Both box corners are in Blender X / Y / Z metres. Error is the largest difference across their six coordinates. The small offsets from floor height follow the originals.

| Asset | Triangles / limit | Shells | Minimum | Maximum | Error (mm) | Names and origin |
|---|---:|---:|---|---|---:|---|
| egg-raw | 336 / 360 | 2 | -0.1763 / -0.1309 / -0.0063 | 0.2007 / 0.1382 / 0.2241 | 0.0000 | match |
| egg-fried | 440 / 440 | 1 | -0.1875 / -0.1592 / -0.0117 | 0.1880 / 0.1973 / 0.0884 | 0.0000 | match |
| fish-raw | 544 / 550 | 1 | -0.2598 / -0.1304 / -0.0054 | 0.3291 / 0.1147 / 0.1816 | 0.0000 | match |
| fish-cut | 480 / 540 | 4 | -0.2358 / -0.1362 / 0.0176 | 0.2388 / 0.1353 / 0.1270 | 0.0000 | match |
| fish-boiled | 360 / 400 | 3 | -0.1797 / -0.1621 / -0.0005 | 0.1841 / 0.1875 / 0.1313 | 0.0000 | match |
| fish-fried | 384 / 400 | 4 | -0.1797 / -0.1611 / -0.0005 | 0.1841 / 0.1875 / 0.2100 | 0.0000 | match |
| prawn-raw | 526 / 540 | 1 | -0.2417 / -0.1782 / 0.0068 | 0.1753 / 0.2598 / 0.1431 | 0.0000 | match |
| prawn-boiled | 526 / 540 | 1 | -0.2417 / -0.1782 / 0.0068 | 0.1753 / 0.2598 / 0.1431 | 0.0000 | match |
| prawn-fried | 526 / 540 | 1 | -0.2417 / -0.1782 / 0.0068 | 0.1753 / 0.2598 / 0.1431 | 0.0000 | match |
| burnt | 400 / 400 | 1 | -0.1909 / -0.1304 / -0.0127 | 0.1890 / 0.1792 / 0.1362 | 0.0000 | match |

Shells are counted after welding coincident positions across UV seams. Each is closed with outward winding. I found no triangle intersections or separate surfaces within 5 mm facing the same way. The shortest mesh edge is 10.20 mm. Separate shells represent individual eggs, slices or bites.

## Art review

The forked tail and prawn fan still have angular tips in close-up. The subtle white flakes on the boiled fish soften at the far end of the game view.

## Rebuild

Run `node blender.mjs make.py` here. The build creates the meshes in Blender, paints the shared atlas, writes the GLBs, checks them and renders the sheet. The turnaround in `concept.png` guided the shapes and palette.

The unlit distance study in `tmp/game.png` approximates a 720p screen with a 45° vertical field of view. The rows show 6 m and 9 m from the front, followed by the same distances from the reverse angle. Ground shadows only appear on the presentation sheet.
