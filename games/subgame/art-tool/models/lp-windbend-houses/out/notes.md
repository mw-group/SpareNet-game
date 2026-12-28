# Windbend roadside set

All eight GLBs passed comparison with their matching files in `refs/`. Every origin is unchanged at (0, 0, 0). Each mesh and node name matches, as does its material assignment. All transforms are identity.

| Model | Triangles / limit | Shells | hard / hard-light shells | Meshes and materials | Largest axis change |
|---|---:|---:|---:|---|---:|
| house | 460 / 480 | 3 | 3 / – | `hard` → `solid` | 0.003% |
| farm | 231 / 250 | 1 | 1 / 2 | `hard` → `solid` · `hard-light` → `lit_shine` | 0.008% |
| cabin | 290 / 290 | 2 | 2 / 2 | `hard` → `solid` · `hard-light` → `lit_shine` | 0.008% |
| hut | 338 / 340 | 1 | 1 / 2 | `hard` → `solid` · `hard-light` → `lit_shine` | 0.004% |
| shed | 410 / 450 | 1 | 1 / 9 | `hard` → `solid` · `hard-light` → `lit_shine` | 0.002% |
| shrine | 226 / 230 | 1 | 1 / – | `hard` → `solid` | 0.013% |
| lighthouse | 569 / 580 | 1 | 2 / 1 | `hard` → `solid` · `hard-light` → `lit_shine` | 0.015% |
| pump | 248 / 250 | 1 | 1 / – | `hard` → `solid` | 0.042% |

Shells count edge-connected surfaces after joining matching positions across UV and material seams. The two orange trees in pots and the cabin barrel stand separately. Glazing fills openings. The lantern joins the lighthouse cap to the tower. Ground-contact bottoms are open.

## Bounds

Blender XYZ in metres, minimum → maximum, rounded to 1 mm. Changes above use the unrounded dimensions. The house retains its +Y awning. The other fronts face −Y. All files use glTF +Y up.

| Model | Reference | Export |
|---|---|---|
| house | (-4.600, -3.300, -0.250) → (4.750, 4.438, 6.100) | (-4.600, -3.300, -0.250) → (4.750, 4.438, 6.100) |
| farm | (-5.310, -3.400, -0.100) → (5.310, 3.400, 6.210) | (-5.310, -3.400, -0.100) → (5.310, 3.400, 6.210) |
| cabin | (-3.800, -4.600, -0.300) → (5.020, 2.500, 4.550) | (-3.800, -4.600, -0.300) → (5.020, 2.500, 4.550) |
| hut | (-4.659, -4.000, -0.500) → (4.659, 4.000, 6.850) | (-4.659, -4.000, -0.500) → (4.659, 4.000, 6.850) |
| shed | (-11.000, -5.630, -0.300) → (11.000, 5.500, 8.985) | (-11.000, -5.630, -0.300) → (11.000, 5.500, 8.985) |
| shrine | (-2.756, -2.600, -0.100) → (2.756, 2.600, 4.775) | (-2.756, -2.600, -0.100) → (2.756, 2.600, 4.776) |
| lighthouse | (-5.707, -6.000, -1.500) → (8.957, 6.000, 20.000) | (-5.706, -5.999, -1.500) → (8.957, 5.999, 20.000) |
| pump | (-1.605, -1.379, -0.310) → (1.605, 2.400, 9.600) | (-1.604, -1.379, -0.310) → (1.604, 2.400, 9.604) |

## Texture and checks

All files embed the same 1024 × 1024 base-colour JPEG at quality 98. The atlas has 10 px between painted regions. SHA-256 of the embedded bytes is `7a7bcf9e4d98bc51d5bec4316b22393031d5d545cf3c7045f4b5d37be2db6702`.

Checked triangle limits, normal direction, UV area and padding, surface intersections and spacing. No vertex colours, compression extensions, lights, cameras or shape keys. The sheet uses emission renders of the exported GLBs. Contact shadows belong to the sheet.

## Trade-offs

The pump uses eight vanes in place of ten. Its legs still get faint at 150 m. I used four porch posts on the cabin to keep the doorway clear. The repeating shutters and vents are easiest to spot close to the back walls.

Rebuild with `node blender.mjs make.py` from this directory. Source paintings and the prompts used with the built-in image tool are in `paint/`. Run `node blender.mjs make.py look skip angles` for the extra inspection views.
