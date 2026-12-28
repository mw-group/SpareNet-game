# Ebbcourt at low tide

The build read each exported GLB and its counterpart in `refs/`. Dimensions are in metres along Blender X, Y and Z. The error column gives the largest change among all six bounding planes in millimetres. Shells count connected surfaces after welding coincident positions to ignore UV and normal splits.

| Asset | Triangles / limit | Shells | Dimensions | Box error (mm) | Names | Origin |
| --- | ---: | ---: | --- | ---: | --- | --- |
| hut | 1434 / 1600 | 51 | 7.2675 × 4.0403 × 5.9000 | 0.000 | match | match |
| palm | 1799 / 1890 | 16 | 4.7439 × 5.3211 × 7.6373 | 0.000 | match | match |
| palm2 | 1798 / 1890 | 16 | 4.5792 × 5.4058 × 6.0261 | 0.000 | match | match |
| canoe | 872 / 880 | 5 | 4.8465 × 0.9716 × 1.1217 | 0.000 | match | match |
| canoe2 | 872 / 880 | 5 | 4.8465 × 0.9716 × 1.1217 | 0.000 | match | match |
| pier | 1498 / 1510 | 46 | 19.9200 × 2.6000 × 3.1000 | 0.000 | match | match |
| wreck | 1885 / 1940 | 44 | 20.8571 × 6.4799 × 8.7751 | 0.000 | match | match |
| arch | 1080 / 1090 | 16 | 18.6969 × 6.7904 × 11.7955 | 0.000 | match | match |

All eight pairs have the same single object and mesh `hard`, material `solid` and identity node transform at (0, 0, 0). The GLBs use +Y up. Each contains positions, normals and one UV set. The two canoe meshes are identical. Only the hull paint coordinates change.

The embedded 1024 × 1024 base color JPEG matches byte for byte across the set. The atlas uses a 6 px bleed on each side of each swatch, leaving 12 px between distinct designs. Repeated boards, foliage and mirrored surfaces reuse UV space. The models have no vertex colors, morph targets, compression extensions, lights or cameras.

## Review

I checked unlit views of the exported files from both sides, the ends, three-quarter angles and at projected game sizes through 80 m. The sheet adds soft shadows on the backdrop. Embedded joints have open ends where covered, and a visibility pass removes fully buried triangles. The spacing check samples four points per triangle, so it cannot rule out every small contact along a joint.

The arch foliage looks angular up close, and the rope and sail markings lose definition at the far end of the range.

Rebuild from the project folder with `node blender.mjs make.py`.
