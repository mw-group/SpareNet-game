# Ladybird rower

2,196 triangles · 1 closed shell · one 1024 × 1024 JPEG at quality 98 embedded in the base colour of `wax`. The 11 UV islands use 79.9% of the atlas with 11.0 px minimum separation. The shortest rest edge is 8.57 mm.

The body, feelers, hands and sculls form one continuous skin. The hands close directly onto the shafts. Up to four influences per vertex. The original origin and rest height of 0.878906 m are preserved, including the paddle tips at -0.073242 m.

## Comparison of the two GLBs

Read back `refs/crew0.glb` and `out/lh-paperboats.glb`. Both have mesh `soft`, material `wax` and the same eight bones in skin order — ‘low’, ‘body’, ‘head’, ‘wingL’, ‘wingR’, ‘shell’, ‘oarL’, ‘oarR’. All node transforms, bone parents, inverse bind matrices, action names, sampled values, time keys and interpolation modes match.

| Action in both | Key range (s) | Reference span (s) | Export span (s) |
|---|---:|---:|---:|
| cheer | 0.041667–1.041667 | 1.000000 | 1.000000 |
| cold | 0.000000–2.041667 | 2.041667 | 2.041667 |
| glanceL | 0.041667–1.208333 | 1.166667 | 1.166667 |
| glanceR | 0.041667–1.208333 | 1.166667 | 1.166667 |
| hit | 0.000000–1.041667 | 1.041667 | 1.041667 |
| left | 0.000000–1.041667 | 1.041667 | 1.041667 |
| right | 0.000000–1.041667 | 1.041667 | 1.041667 |
| row | 0.041667–1.208333 | 1.166667 | 1.166667 |
| wait | 0.041667–3.791667 | 3.750000 | 3.750000 |

Some clips start at 1/24 s. The range includes this offset. Each span runs from the first key to the last.

## Limitations

The glove fingers read best from the front. Their grooves are painted and the grips stay closed. The shoulder still compresses on the inside of the deepest sideways glance.
