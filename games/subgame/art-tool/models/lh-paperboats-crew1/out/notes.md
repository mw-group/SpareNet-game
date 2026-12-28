# Paperboats · Garden snail · Crew 1

2,196 triangles, 1,100 welded vertices, 1 connected closed shell. The snail, grips and leaf oars form one continuous surface. One 1024 × 1024 JPEG base color, quality 98. Material `wax`. Maximum 3 weights per vertex.

The 0.849609 m height matches the original. I kept the original boat-relative origin and oar pivots. The blade tips reach -0.070312 m in the rest pose.

The nearest disjoint triangles in the rest pose are 5.09 mm apart. UV islands have at least 15 pixels of separation.

## File comparison

Read back `refs/crew1.glb` and `lh-paperboats-crew1.glb`. Both contain mesh `soft` and bones `low`, `body`, `head`, `wingL`, `wingR`, `shell`, `oarL`, `oarR`. Node transforms, hierarchy, inverse bind matrices, channel targets, sampled key times, values and interpolation match. All nine action names and time ranges match, including the single-key channels that start at zero.

| Action | Source range (s) | Export range (s) | Both lengths (s) |
| --- | ---: | ---: | ---: |
| cheer | 0.041667 – 1.041667 | 0.041667 – 1.041667 | 1.000000 |
| cold | 0.000000 – 2.041667 | 0.000000 – 2.041667 | 2.041667 |
| glanceL | 0.041667 – 1.208333 | 0.041667 – 1.208333 | 1.166667 |
| glanceR | 0.041667 – 1.208333 | 0.041667 – 1.208333 | 1.166667 |
| hit | 0.000000 – 1.041667 | 0.000000 – 1.041667 | 1.041667 |
| left | 0.000000 – 1.041667 | 0.000000 – 1.041667 | 1.041667 |
| right | 0.000000 – 1.041667 | 0.000000 – 1.041667 | 1.041667 |
| row | 0.041667 – 1.208333 | 0.041667 – 1.208333 | 1.166667 |
| wait | 0.041667 – 3.791667 | 0.041667 – 3.791667 | 3.750000 |

## What I would refine

The clenched fingers rely on painted creases. The feeler tips still show facets up close, and the nearer cheek compresses slightly at the widest glance.
