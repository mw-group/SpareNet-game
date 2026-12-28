# Six Town · Postal set

All nine GLBs use the same embedded 1024 × 1024 quality-99 JPEG (621,348 bytes). Both materials sample the one Base Color texture. Repeated fabric, paper, folds and motifs reuse UVs. The atlas reserves five pixels per side for a ten-pixel gap between charts.

`SHA-256 ec56a12fa4c15a7db11e7b19db07f52217f4a28d4a0cb6e2540ef3dd65064e34`

## Export check

The script reads the finished GLBs and their references. Object `hard` uses mesh `hard` and material `solid`. Object `hard-light` uses mesh `hard.001` and material `lit_shine`. Each origin remains at (0, 0, 0) with identity transforms. The largest difference is measured across the three overall dimensions.

| File | Tris / cap | Shells | Solid + glow | Mesh names | Materials | Origin | Max size change |
| --- | ---: | ---: | --- | --- | --- | --- | ---: |
| door-a.glb | 758 / 930 | 2 | 3 + 3 | match | match | match | 0.000% |
| door-b.glb | 758 / 870 | 2 | 3 + 3 | match | match | match | 0.000% |
| door-c.glb | 758 / 820 | 2 | 3 + 3 | match | match | match | 0.000% |
| home-a.glb | 778 / 880 | 2 | 2 + 1 | match | match | match | 0.000% |
| home-b.glb | 778 / 830 | 2 | 2 + 1 | match | match | match | 0.000% |
| home-c.glb | 778 / 780 | 2 | 2 + 1 | match | match | match | 0.000% |
| parcel-a.glb | 374 / 470 | 1 | 1 + 1 | match | match | match | 0.000% |
| parcel-b.glb | 374 / 420 | 1 | 1 + 1 | match | match | match | 0.000% |
| parcel-c.glb | 374 / 380 | 1 | 1 + 1 | match | match | match | 0.000% |

Shells count connected surfaces after joining matching positions across UV and material seams. Solid + glow counts each object separately. The mat and weighted balloon are separate, as are the wrapped box and its tied bow. The marks share edges with the surrounding surface. Every assembled edge has two oppositely wound faces. No triangle intersections, duplicate triangles, sub-centimetre edges or clearances under 5 mm between non-adjacent triangles were found.

## Bounds in metres

These are the exported glTF X Y Z coordinates with Y up, rounded to millimetres. Each mesh object's dimensions were also checked separately against the 2% limit.

| File | Reference min | Reference max | Export min | Export max |
| --- | --- | --- | --- | --- |
| door-a.glb | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 |
| door-b.glb | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 |
| door-c.glb | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 | -0.404 -0.010 -0.444 | 0.620 1.544 0.620 |
| home-a.glb | -0.317 0.003 -0.317 | 0.317 0.688 0.317 | -0.317 0.003 -0.317 | 0.317 0.688 0.317 |
| home-b.glb | -0.317 0.003 -0.317 | 0.317 0.688 0.317 | -0.317 0.003 -0.317 | 0.317 0.688 0.317 |
| home-c.glb | -0.317 0.003 -0.317 | 0.317 0.688 0.317 | -0.317 0.003 -0.317 | 0.317 0.688 0.317 |
| parcel-a.glb | -0.317 0.003 -0.317 | 0.317 0.578 0.317 | -0.317 0.003 -0.317 | 0.317 0.578 0.317 |
| parcel-b.glb | -0.317 0.003 -0.317 | 0.317 0.578 0.317 | -0.317 0.003 -0.317 | 0.317 0.578 0.317 |
| parcel-c.glb | -0.317 0.003 -0.317 | 0.317 0.578 0.317 | -0.317 0.003 -0.317 | 0.317 0.578 0.317 |

## Art review

The balloon cord can get faint at a distance. The bow partly covers the tip of the yellow triangle at low front angles. The stitches and postmarks read best up close.

Rebuild with `node blender.mjs make.py`. The sheet uses the reimported assets in emission. Soft contact shadows and captions belong to the sheet only.
