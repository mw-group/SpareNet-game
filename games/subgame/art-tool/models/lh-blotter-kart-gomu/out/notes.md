# Gomu · Matchbox racer

3,466 triangles, two closed shells in one skinned mesh. The bear is continuous. The match stems and steering column join the kart at sockets in the deck. Wheels are separate game assets.

One embedded 1024 × 1024 RGB JPEG, quality 98. The unlit base colour uses 83.9% of the atlas with 9.9 px minimum spacing between islands. The reference assigns only `solid`. Its unused `wax` material is retained.

## GLB comparison

Both files contain mesh `body` and bones `cart`, `body`, `head`, `armL`, `armR`. All bounds match, including the top at 1.599121 m and underside at 0.229980 m. The hierarchy, rest transforms, inverse bind matrices, animation channels, sample times, values and interpolation match.

| Motion | First key (s) | Original end (s) | Export end (s) | Key span in both (s) |
| --- | ---: | ---: | ---: | ---: |
| air | 0.000000 | 0.375000 | 0.375000 | 0.375000 |
| cheer | 0.041667 | 1.125000 | 1.125000 | 1.083333 |
| hit | 0.041667 | 1.458333 | 1.458333 | 1.416667 |
| idle | 0.041667 | 2.791667 | 2.791667 | 2.750000 |
| lean | 0.041667 | 1.291667 | 1.291667 | 1.250000 |

Blender checked 665 poses at 96 Hz without finding intersections between triangles that share no vertices.

## Remaining compromise

The outer paw comes off the steering rim during the deepest lean. The fixed arm motion has no wrist control. The curled fingers share a silhouette, with their separation painted into the texture.
