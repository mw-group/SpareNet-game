# Teo

5,452 triangles · 1 connected shell · 1 embedded 1024 × 1024 JPEG Base Color map · 1.644043 m tall

The mesh is closed after welding UV splits. It has at most four bone weights per vertex. UV islands have at least 8 pixels of padding between them. The rest surface passed the 4 mm clearance test for disjoint triangles with aligned normals.

## Comparison of the two GLBs

Both files have mesh `body`, material `wax` and bones `hips`, `chest`, `head`, `armL`, `armR`, `legL`, `legR`. Hierarchy, rest transforms, inverse bind matrices, motion names, target channels, sample times and values match exactly. The table gives first and last timestamps in seconds, including any initial offset.

| Motion | Reference | Export | Length in both |
| --- | ---: | ---: | ---: |
| cheer | 0.041667 – 1.791667 | 0.041667 – 1.791667 | 1.750000 s |
| fish | 0.000000 – 3.791667 | 0.000000 – 3.791667 | 3.791667 s |
| pick | 0.041667 – 0.625000 | 0.041667 – 0.625000 | 0.583333 s |
| reel | 0.000000 – 1.041667 | 0.000000 – 1.041667 | 1.041667 s |
| sit | 0.000000 – 4.041667 | 0.000000 – 4.041667 | 4.041667 s |
| stand | 0.041667 – 3.791667 | 0.041667 – 3.791667 | 3.750000 s |
| talk | 0.041667 – 2.541667 | 0.041667 – 2.541667 | 2.500000 s |
| walk | 0.041667 – 0.708333 | 0.041667 – 0.708333 | 0.666667 s |
| wave | 0.041667 – 2.541667 | 0.041667 – 2.541667 | 2.500000 s |
| work | 0.000000 – 1.125000 | 0.000000 – 1.125000 | 1.125000 s |

I checked 1,594 poses from the exported clips at the original samples and at 60 Hz. I found no intersections between nonadjacent triangles.

## Art note

The raised sleeves still pinch slightly at the shoulders in the cheer. The seven-bone rig also keeps the smile and fingers fixed during dialogue.

Rebuild with `node blender.mjs make.py`. The built-in image tool’s concept and its prompt are in `concept.png` and `prompt-concept.txt`.
