# Pell

5,484 triangles · 3 connected shells after welding the UV splits · 1.650391 m tall

The body runs continuously from the soles to the crown. The spectacles and the bow are separate. A single 1024 × 1024 JPEG supplies the base colour. The UV triangles cover 82.1% of the atlas. No vertex colours, shape keys or external files.

## File comparison

Compared `refs/pell.glb` and `out/lh-answerisle-pell.glb` after writing. Mesh `body`, material `wax` and all 7 joint names match. The joint order is hips, chest, head, armL, armR, legL, legR. Node transforms, hierarchy, inverse bind matrices and every sampled channel, time and value match exactly.

All 10 clip names and lengths match. Times are in seconds. Some tracks start on frame one and some have a constant key at zero, so both time bounds are included.

| Action | Original start | Original end | Export start | Export end | Span |
| --- | ---: | ---: | ---: | ---: | ---: |
| cheer | 0.041667 | 1.791667 | 0.041667 | 1.791667 | 1.750000 |
| fish | 0.000000 | 3.791667 | 0.000000 | 3.791667 | 3.791667 |
| pick | 0.041667 | 0.625000 | 0.041667 | 0.625000 | 0.583333 |
| reel | 0.000000 | 1.041667 | 0.000000 | 1.041667 | 1.041667 |
| sit | 0.000000 | 4.041667 | 0.000000 | 4.041667 | 4.041667 |
| stand | 0.041667 | 3.791667 | 0.041667 | 3.791667 | 3.750000 |
| talk | 0.041667 | 2.541667 | 0.041667 | 2.541667 | 2.500000 |
| walk | 0.041667 | 0.708333 | 0.041667 | 0.708333 | 0.666667 |
| wave | 0.041667 | 2.541667 | 0.041667 | 2.541667 | 2.500000 |
| work | 0.000000 | 1.125000 | 0.000000 | 1.125000 | 1.125000 |

## Remaining compromise

The sleeve narrows when the arm lifts high. I kept the original seven-bone rig and tucked the waving side of the bob higher to clear the cuff. The fingers are individually shaped but move with the hand.
