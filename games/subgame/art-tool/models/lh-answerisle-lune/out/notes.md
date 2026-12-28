# Lune

5,484 triangles · 2,746 geometric vertices · 2 closed shells (figure including ponytail, separate bow). Shortest rest edge 8.40 mm. Height 1.5625 m, matching the reference. Feet at zero.

One embedded 1024 × 1024 JPEG (quality 98), base colour only, 85.1% UV coverage. Charts have 12 px gutters. Highlights, shadows and embroidery are baked in. The engine uses the plain `wax` material.

## File comparison

Read back `refs/lune.glb` and `out/lh-answerisle-lune.glb`. The mesh and object names match (`body`), as do the material (`wax`), armature (`person`), hierarchy, rest transforms and inverse bind matrices. Both files have the same seven joints in skin order.

hips, chest, head, armL, armR, legL, legR

All ten action names, targets, sample times, values and interpolation modes match exactly. Times below are seconds. The start and end columns apply to both files, including constant tracks starting at zero.

| Action | Start | End | Reference length | Export length |
| --- | ---: | ---: | ---: | ---: |
| cheer | 0.041667 | 1.791667 | 1.750000 | 1.750000 |
| fish | 0.000000 | 3.791667 | 3.791667 | 3.791667 |
| pick | 0.041667 | 0.625000 | 0.583333 | 0.583333 |
| reel | 0.000000 | 1.041667 | 1.041667 | 1.041667 |
| sit | 0.000000 | 4.041667 | 4.041667 | 4.041667 |
| stand | 0.041667 | 3.791667 | 3.750000 | 3.750000 |
| talk | 0.041667 | 2.541667 | 2.500000 | 2.500000 |
| walk | 0.041667 | 0.708333 | 0.666667 | 0.666667 |
| wave | 0.041667 | 2.541667 | 2.500000 | 2.500000 |
| work | 0.000000 | 1.125000 | 1.125000 | 1.125000 |

Blender checked 532 integer frames at 24 fps across the ten clips, with no intersections between non-adjacent triangles. Reimported vertex positions matched within 0.01 mm at every checked frame. Maximum of four influences per vertex.

## Remaining compromise

The shoulder narrows at the highest reach and the front skirt pleats compress when seated. The seven-bone rig gives the fingers and hair no independent motion.

## Rebuild

Run `node blender.mjs make.py` from the model folder. The build uses the saved original turnaround in `concept.png` as a painting source.
