# Fish1 · Market bakery

3,786 triangles in 1 continuous closed shell. One embedded 1024 × 1024 JPEG base colour atlas at quality 98. The 24 UV islands use 84.8% of the atlas with at least 9 px between islands.

Height matches at 1.614192 m. The original soles reached 5.49 mm below the pitch. I grounded the boots and added that height to the crown, keeping every joint in place.

## File comparison

Read `refs/fish1.glb` and `out/lh-kickabout-fish1.glb` after export. Both contain mesh `body`, material `wax` and armature `fish1`. All bone names, parent relationships, rest transforms and inverse bind matrices match.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`.

The original sampled channels, interpolation, key times and values match exactly. Durations below run from the first key to the last, in seconds.

| Motion | Reference | Export |
|---|---:|---:|
| cheer | 1.250000 | 1.250000 |
| draw | 0.250000 | 0.250000 |
| fall | 1.083333 | 1.083333 |
| idle | 3.000000 | 3.000000 |
| kick | 0.500000 | 0.500000 |
| pass | 0.416667 | 0.416667 |
| run | 0.666667 | 0.666667 |
| sad | 3.750000 | 3.750000 |
| slide | 0.916667 | 0.916667 |
| sprint | 0.500000 | 0.500000 |

The reimport passed all 306 integer frames at 24 fps with no detected intersections between triangles that share no vertices. The maximum number of joint weights per vertex is 2.

## Limits

The rolled cuffs compress at the deepest sprint bend. The split apron follows the thighs, so its hem moves more stiffly than loose canvas. The ponytail follows the head on the original rig.

Rebuild with `node blender.mjs make.py` from the project directory. The built-in image tool supplied `concept.png` and `portrait.png`. Their prompts are in `concept-prompt.txt` and `portrait-prompt.txt`.
