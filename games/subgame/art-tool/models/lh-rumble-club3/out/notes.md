# Club 3 · Bowling frog

5,998 triangles, 1 continuous closed shell, 1.382977 m tall. One 1024 × 1024 high-quality JPEG supplies the base colour for `wax`. The light, contact shadows and reflections are painted in. The skin uses at most four influences per vertex.

## File comparison

Read back `refs/club3.glb` and `out/lh-rumble-club3.glb`. Both have the single mesh `soft` on `club3`. All 16 bone names, parents, rest transforms and inverse bind matrices match.

`hips`, `chest`, `head`, `earL`, `earR`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `tail`, `legL`, `shinL`, `legR`, `shinR`

All seven action names and lengths match. The sampled channels and timing data are byte-identical. Lengths run from first to last key. Both files start at 1/24 s.

| Action | Reference length (s) | Export length (s) | Last key (s) |
| --- | ---: | ---: | ---: |
| cheer | 1.000000 | 1.000000 | 1.041667 |
| clap | 1.250000 | 1.250000 | 1.291667 |
| glad | 1.666667 | 1.666667 | 1.708333 |
| idle | 3.250000 | 3.250000 | 3.291667 |
| ready | 3.000000 | 3.000000 | 3.041667 |
| sad | 2.583333 | 2.583333 | 2.625000 |
| throw | 2.250000 | 2.250000 | 2.291667 |

## Remaining compromises

The raised arms clip the sides of the head during `cheer`. The fingertips briefly clip the crown in `glad`. The throwing sleeve pinches at full twist. The fixed smile leaves the bowed pose to convey sadness.
