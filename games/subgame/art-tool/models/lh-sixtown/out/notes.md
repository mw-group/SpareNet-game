# Six Town postman

4,500 triangles · 2,830 body and 1,670 face · 2.270607 m tall  
One embedded 1024 × 1024 JPEG · wax · base color only · 10 px minimum UV gutter  
One connected shell per mesh. The two meshes meet at the neck. Welding identical positions gives 1 closed shell, including the straps, satchel and letter.

## File comparison

Read back from refs/man.glb and out/lh-sixtown.glb. Both have the same mesh, material and bone names, rest transforms and inverse bind matrices. At most 3 bone influences per vertex. The neck seam has matching weights on both meshes.

| | Reference | Export |
| --- | --- | --- |
| Meshes | body, face | body, face |
| Bones | hips, chest, head, bag, armL, armR, legL, legR | hips, chest, head, bag, armL, armR, legL, legR |
| Material | wax | wax |

All eight actions have identical channels, interpolation, sample times and values. Lengths below run from the first sample to the last, in seconds. Both files start at 1/24 s.

| Reference | Export | Reference length | Export length | Last time in both |
| --- | --- | ---: | ---: | ---: |
| bump | bump | 1.250000 | 1.250000 | 1.291667 |
| cheer | cheer | 1.500000 | 1.500000 | 1.541667 |
| look | look | 3.333333 | 3.333333 | 3.375000 |
| over | over | 0.583333 | 0.583333 | 0.625000 |
| push | push | 0.500000 | 0.500000 | 0.541667 |
| stand | stand | 3.000000 | 3.000000 | 3.041667 |
| walk | walk | 0.500000 | 0.500000 | 0.541667 |
| wave | wave | 2.500000 | 2.500000 | 2.541667 |

## Remaining rough edges

The raised cuffs and gloves can clip the cheeks or ears in bump, cheer and wave. The finger shapes are angular in close-up.
