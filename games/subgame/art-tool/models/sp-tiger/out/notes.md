# Satsuma · sp-tiger

5,474 triangles (4,820 body, 654 team). One embedded 1024 × 1024 JPEG, quality 97, about 82% UV coverage and at least 10 px between charts. Four influences maximum. The unlit sheet shows neutral wool tinted red and a posed smile in the turnaround. The snowballs in knead and throw are sheet props at hold.R.

One closed shell after welding seams. No detached solids or rest-pose triangle crossings. The body is one continuous piece through the gold scarf keeper. The two team shells are the scarf and pompom. Shared edges have identical skin weights.

**Remaining issue**  Some poses exceed 20 mm of self-intersection. Watch the paws against the legs in knead, the raised arm against the cheek in glad, and the tucked legs in up. Leg and torso overlaps reached an estimated 8 cm in the frame scan. The shoulder narrows on extreme twists.

## Rig comparison

Read back `refs/sp-moves.glb` and `out/sp-tiger.glb`. All 42 bone names, parent links, rest transforms and inverse bind matrices match. All 21 action names, times and sampled values match exactly. Durations below are in frames at 30 fps, excluding the end sample.

| Action | Source | Tiger |
|---|---:|---:|
| idle | 72 | 72 |
| walk | 24 | 24 |
| run | 15 | 15 |
| knead | 36 | 36 |
| carry | 60 | 60 |
| carry-run | 15 | 15 |
| aim | 30 | 30 |
| throw | 21 | 21 |
| throw-big | 39 | 39 |
| hit | 15 | 15 |
| fall-back | 33 | 33 |
| fall-front | 33 | 33 |
| up | 30 | 30 |
| up-front | 30 | 30 |
| dizzy | 60 | 60 |
| dodge | 18 | 18 |
| slide | 30 | 30 |
| glad | 72 | 72 |
| glad-2 | 60 | 60 |
| sad | 84 | 84 |
| sad-2 | 78 | 78 |

**Matching bones**  ‘root’, ‘hips’, ‘spine’, ‘chest’, ‘neck’, ‘head’, ‘jaw’, ‘brow.L’, ‘lid.L’, ‘ear1.L’, ‘ear2.L’, ‘brow.R’, ‘lid.R’, ‘ear1.R’, ‘ear2.R’, ‘shoulder.L’, ‘arm1.L’, ‘arm2.L’, ‘hand.L’, ‘fingers.L’, ‘thumb.L’, ‘shoulder.R’, ‘arm1.R’, ‘arm2.R’, ‘hand.R’, ‘fingers.R’, ‘thumb.R’, ‘hold.R’, ‘leg1.L’, ‘leg2.L’, ‘foot.L’, ‘toe.L’, ‘leg1.R’, ‘leg2.R’, ‘foot.R’, ‘toe.R’, ‘tail1’, ‘tail2’, ‘tail3’, ‘mouth.L’, ‘mouth.R’, ‘tongue’.

Rebuild with `node blender.mjs make.py`. The script also generates the sheet from a reimport of the finished GLB.
