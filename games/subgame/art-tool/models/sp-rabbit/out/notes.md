# Saffron · snowball fight

5,318 triangles across `body` (4,720) and `team` (598). One embedded 1024 × 1024 JPEG, quality 97, shared by both unlit materials. UV coverage is 80.3% with at least 10 px between charts. Four weights maximum. The skull reaches 1.200 m in bind pose.

There are 3 connected shells when counted per object after welding UV splits. The body has 1, and the team mesh has 2 (scarf and pompom). Their boundaries meet with shared positions and weights. The combined surface has 1 component and no open edges.

Only the facial surface, its local weights and the facial texture charts changed. `proof-face.png` compares both rest faces, then shows `idle` 06, `glad` 05, the scream in `fall-back` 06 and `sad` 17. The camera follows the head.

Rebuild from the project directory with `node blender.mjs make.py`. The turnaround uses neutral team wool. Motion panels preview the team tint.

## Motion check

Compared `refs/sp-moves.glb` with the exported `sp-rabbit.glb`. All 42 joint names, local rest transforms, inverse bind matrices and all 21 sampled clips match. The time arrays and animation values compare exactly.

| Action | Reference (s) | Rabbit (s) |
| --- | ---: | ---: |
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

The two joint lists match in this order.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `brow.L`, `lid.L`, `ear1.L`, `ear2.L`, `brow.R`, `lid.R`, `ear1.R`, `ear2.R`, `shoulder.L`, `arm1.L`, `arm2.L`, `hand.L`, `fingers.L`, `thumb.L`, `shoulder.R`, `arm1.R`, `arm2.R`, `hand.R`, `fingers.R`, `thumb.R`, `hold.R`, `leg1.L`, `leg2.L`, `foot.L`, `toe.L`, `leg1.R`, `leg2.R`, `foot.R`, `toe.R`, `tail1`, `tail2`, `tail3`, `mouth.L`, `mouth.R`, `tongue`.

## Surface checks

No intersections at rest. The facial surface, lips, incisors and tongue had no non-adjacent triangle intersections with each other in 876 samples. Full blinks read as squints.

Existing body contacts exceed 2 cm. At `glad` frame 5 a left upper-arm vertex sits 11.4 cm inside the back of the head in both versions. The paws also clip the scarf and face in some poses, and the legs overlap in `sad`. The body and clips were kept unchanged.
