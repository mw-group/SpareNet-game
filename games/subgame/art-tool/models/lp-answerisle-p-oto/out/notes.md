# Oto

3,200 triangles · 1,602 welded vertices · 1 continuous closed shell · 1.589355 m tall

One 1024 × 1024 JPEG in the base colour of `wax`. The atlas uses 84.3% of the image with 12 px or more between charts. No vertex colours. At most four joint weights per vertex.

## File comparison

Read `refs/p-oto.glb` and `out/lp-answerisle-p-oto.glb` after export. All names match.

- Mesh in both files — `body`
- Armature in both files — `person`
- Bones in both files — `hips`, `chest`, `head`, `armL`, `armR`, `legL`, `legR`

The hierarchy, rest transforms, inverse bind matrices and all ten sampled actions match. The comparison checked every channel, interpolation mode, key time and value. Durations below use the last key minus the first across each action, in seconds.

| Action | Reference | Export | First to last key in both files |
|:--|--:|--:|--:|
| cheer | 1.750000 | 1.750000 | 0.041667 – 1.791667 |
| fish | 3.791667 | 3.791667 | 0.000000 – 3.791667 |
| pick | 0.583333 | 0.583333 | 0.041667 – 0.625000 |
| reel | 1.041667 | 1.041667 | 0.000000 – 1.041667 |
| sit | 4.041667 | 4.041667 | 0.000000 – 4.041667 |
| stand | 3.750000 | 3.750000 | 0.041667 – 3.791667 |
| talk | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| walk | 0.666667 | 0.666667 | 0.041667 – 0.708333 |
| wave | 2.500000 | 2.500000 | 0.041667 – 2.541667 |
| work | 1.125000 | 1.125000 | 0.000000 – 1.125000 |

I checked 2,122 poses from the exported skin at 96 samples per second. No intersections were detected between triangles that do not share vertices.

## Art notes

The painted fingers can read as mittens in profile. The sleeves narrow a little during the wave. The shoes dip below ground during `pick` by about 39 mm, compared with 40 mm on the original figure.
