# Tallow • Chandlers’ Guild

Rebuild with `node blender.mjs make.py`. The Blender script generates the atlas, meshes, exports, this audit and the two-view sheet. Run `node blender.mjs make.py -- refs` for the original lineup or `node blender.mjs make.py -- study` for five inspection angles. Use `-- detail` for close views and `-- range` for distance checks.

## Export audit

Counts come from the exported GLB index buffers. Shells count connected surfaces after welding identical positions across UV seams and mesh boundaries. The last column counts them separately in each named object.

| Asset | Triangles / limit | Shells | By object |
|:--|--:|--:|:--|
| p-door-gate | 2524 / 2630 | 2 | hard 1, hard-light 1 |
| p-door-iron | 1764 / 2720 | 3 | hard 3 |
| p-door-wood | 1604 / 1670 | 1 | hard 1 |
| p-door-wax | 1116 / 1170 | 1 | soft 1 |
| p-pillar | 1036 / 1060 | 1 | soft 1, hard 2 |
| p-seal | 872 / 880 | 1 | soft 1, hard 1 |
| p-valve | 1130 / 1140 | 1 | hard 1 |

One shared 1024 × 1024 JPEG, quality 98, embedded byte-for-byte in each file. The atlas gives each region five pixels of bleed per side. Each UV triangle stays within a padded region. The seven exports use only positions, normals and one UV set. The lit flame uses lit_shine.

JPEG SHA-256 `476bb60054b1f8dadd5d70778e6ab2efc76bb892a190bb10fe41ca01c05ec65d`

Every welded edge is shared by two consistently wound triangles. No intersections were found between triangles with disjoint vertices. The shortest edge exceeds 1 cm. Sampled rays found no similarly oriented layers within 5 mm. The gate flame and the two iron pull rings are independent. Wax and stone meet at shared edge positions.

## Reference comparison

GLB coordinates use X, Y up, Z forward, in metres. The boxes below give the measured bounds of both files to four decimals. All objects have identity transforms and their local origins remain at (0, 0, 0). Names are compared as object / mesh / material.

| Asset | Reference and export names | Reference bounds | Export bounds | Largest size change | Origin |
|:--|:--|:--|:--|--:|:--|
| p-door-gate | hard / hard / solid<br>hard-light / hard.001 / lit_shine | (-1.0200, 0.0200, -0.0700) to (1.0200, 3.1600, 0.1300) | (-1.0200, 0.0200, -0.0700) to (1.0200, 3.1600, 0.1300) | 0.0000% | Match |
| p-door-iron | hard / hard / solid | (-0.9700, 0.0200, -0.1300) to (0.9700, 3.0800, 0.1300) | (-0.9700, 0.0200, -0.1300) to (0.9700, 3.0800, 0.1300) | 0.0000% | Match |
| p-door-wood | hard / hard / solid | (-0.9750, 0.0200, -0.1430) to (0.9750, 3.0800, 0.1412) | (-0.9750, 0.0200, -0.1430) to (0.9750, 3.0800, 0.1412) | 0.0000% | Match |
| p-door-wax | soft / soft / wax | (-1.0906, -0.1408, -0.4389) to (1.0972, 3.0631, 0.4382) | (-1.0906, -0.1408, -0.4389) to (1.0972, 3.0631, 0.4382) | 0.0000% | Match |
| p-pillar | soft / soft / wax<br>hard / hard / solid | (-0.6500, 0.0000, -0.6500) to (0.6500, 3.4000, 0.6500) | (-0.6500, 0.0000, -0.6500) to (0.6500, 3.4000, 0.6500) | 0.0000% | Match |
| p-seal | soft / soft / wax<br>hard / hard / solid | (-0.4850, 0.0000, -0.5600) to (0.4850, 1.3133, 0.5600) | (-0.4850, 0.0000, -0.5600) to (0.4850, 1.3133, 0.5600) | 0.0000% | Match |
| p-valve | hard / hard / solid | (-0.3320, -0.0069, -0.3320) to (0.3320, 1.2500, 0.5086) | (-0.3320, -0.0069, -0.3320) to (0.3320, 1.2500, 0.5086) | 0.0000% | Match |

## Art review

I would like more unique grain on the reverse of the doors. Reusing the painted faces preserves detail in the shared atlas, but the mirrored wear is visible when walking around them. The narrowest wax tips still show facets up close.
