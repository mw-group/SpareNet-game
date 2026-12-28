# Butterscotch

5,476 triangles. One embedded 1024 × 1024 JPEG, with 12 px between chart bounds. Both materials use the same unlit base colour. The game tints the white scarf and pompom together.

3 loose shells after welding UV seams within each object. The body is continuous. The scarf and pompom share the team mesh. All borders match in position and skin weight, forming one closed surface across materials. No self-intersections in the rest pose.

## Motion checks

Read refs/sp-moves.glb and out/sp-horse.glb. All 42 joint names, rest transforms and inverse bind matrices match. All 21 action names, channel targets and sampled curves match at 30 fps.

| Action | Reference (s) | Horse (s) |
|---|---:|---:|
| idle | 2.40 | 2.40 |
| walk | 0.80 | 0.80 |
| run | 0.50 | 0.50 |
| knead | 1.20 | 1.20 |
| carry | 2.00 | 2.00 |
| carry-run | 0.50 | 0.50 |
| aim | 1.00 | 1.00 |
| throw | 0.70 | 0.70 |
| throw-big | 1.30 | 1.30 |
| hit | 0.50 | 0.50 |
| fall-back | 1.10 | 1.10 |
| fall-front | 1.10 | 1.10 |
| up | 1.00 | 1.00 |
| up-front | 1.00 | 1.00 |
| dizzy | 2.00 | 2.00 |
| dodge | 0.60 | 0.60 |
| slide | 1.00 | 1.00 |
| glad | 2.40 | 2.40 |
| glad-2 | 2.00 | 2.00 |
| sad | 2.80 | 2.80 |
| sad-2 | 2.60 | 2.60 |

## What I would refine

The pupils squash during blinks. The shoulder pinches at full twist. Contact tests estimate overlap above 20 mm in knead (about 29 mm at the hooves) and glad (about 33 mm near the raised arm). The legs can flatten during high kicks.
