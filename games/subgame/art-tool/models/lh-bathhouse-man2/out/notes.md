# Bathhouse guest · man2

6,412 triangles, 1 closed shell after welding UV seams, 1.385620 m from sole to crown in both files. I placed the soles at zero. The source floats 14 mm above zero.

One 1024 × 1024 JPEG at quality 97 supplies the base color. The 13 UV islands cover 86.6% of the atlas with at least 12 px between islands. The shortest mesh edge is 8.2 mm. The grip in handL is open for the separate bat.

## File comparison

I read `refs/man2.glb` and `out/lh-bathhouse-man2.glb`. Both contain the single mesh `soft` with material `wax` and armature `man2`. All 14 bone names, parent links, rest transforms and inverse bind matrices match.

`hips`, `chest`, `head`, `tail`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `legR`, `shinR`

All 12 action names, channels, interpolation modes, sample times and values match exactly. Each clip starts at 1/24 s. The end columns include this offset, and the last column measures elapsed time from the first sample.

| Action | Source end (s) | Export end (s) | Span in both (s) |
|---|---:|---:|---:|
| back | 0.791667 | 0.791667 | 0.750000 |
| cheer | 1.041667 | 1.041667 | 1.000000 |
| chop | 0.875000 | 0.875000 | 0.833333 |
| clap | 1.291667 | 1.291667 | 1.250000 |
| fore | 0.875000 | 0.875000 | 0.833333 |
| glad | 1.541667 | 1.541667 | 1.500000 |
| idle | 3.291667 | 3.291667 | 3.250000 |
| ready | 2.375000 | 2.375000 | 2.333333 |
| run | 0.458333 | 0.458333 | 0.416667 |
| sad | 1.708333 | 1.708333 | 1.666667 |
| serve | 1.291667 | 1.291667 | 1.250000 |
| smash | 1.041667 | 1.041667 | 1.000000 |

## Remaining limitations

The raised arms can clip the hair or cheek in `cheer`, `glad` and `smash`. The fabric also pinches at the shoulder during the highest lifts. The finger separations are painted over a curled grip. I checked the hand against the rig, but the separate bat was unavailable for a fit test.
