# Cinnamon · SP-Monkey

5,480 triangles. The body uses 4,892 and the team wool uses 588.

There are 3 surface shells after welding UV splits within each mesh. The body is one continuous shell. The scarf and bobble are the two parts of `team`. They share weighted boundary positions with the body. Welding the material boundaries gives one closed surface.

One embedded 1024 × 1024 JPEG serves both unlit materials. The 41 UV islands cover 55.0% of the atlas before padding. The closest pair is 9.4 pixels apart. The sheet previews a red team tint over the neutral wool.

## Motion check

I read `refs/sp-moves.glb` and the exported `sp-monkey.glb`. All 42 joint names and their order, the joint hierarchy, rest transforms and inverse bind matrices match. All 21 action names, targets, sample times and values match. The two columns below give durations in seconds.

| Action | Reference | Monkey |
| --- | ---: | ---: |
| idle | 2.400 | 2.400 |
| walk | 0.800 | 0.800 |
| run | 0.500 | 0.500 |
| knead | 1.200 | 1.200 |
| carry | 2.000 | 2.000 |
| carry-run | 0.500 | 0.500 |
| aim | 1.000 | 1.000 |
| throw | 0.700 | 0.700 |
| throw-big | 1.300 | 1.300 |
| hit | 0.500 | 0.500 |
| fall-back | 1.100 | 1.100 |
| fall-front | 1.100 | 1.100 |
| up | 1.000 | 1.000 |
| up-front | 1.000 | 1.000 |
| dizzy | 2.000 | 2.000 |
| dodge | 0.600 | 0.600 |
| slide | 1.000 | 1.000 |
| glad | 2.400 | 2.400 |
| glad-2 | 2.000 | 2.000 |
| sad | 2.800 | 2.800 |
| sad-2 | 2.600 | 2.600 |

### Matching joints

‘root’, ‘hips’, ‘spine’, ‘chest’, ‘neck’, ‘head’, ‘jaw’, ‘brow.L’, ‘lid.L’, ‘ear1.L’, ‘ear2.L’, ‘brow.R’, ‘lid.R’, ‘ear1.R’, ‘ear2.R’, ‘shoulder.L’, ‘arm1.L’, ‘arm2.L’, ‘hand.L’, ‘fingers.L’, ‘thumb.L’, ‘shoulder.R’, ‘arm1.R’, ‘arm2.R’, ‘hand.R’, ‘fingers.R’, ‘thumb.R’, ‘hold.R’, ‘leg1.L’, ‘leg2.L’, ‘foot.L’, ‘toe.L’, ‘leg1.R’, ‘leg2.R’, ‘foot.R’, ‘toe.R’, ‘tail1’, ‘tail2’, ‘tail3’, ‘mouth.L’, ‘mouth.R’, ‘tongue’.

## Remaining issue

Some close contacts still exceed 2 cm, especially at the hips in deep folds and where the raised arm passes the ear. The shared animation curves are unchanged.

## Rebuild

Run `node blender.mjs make.py` in this directory. The sheet uses a fresh import of the exported GLB.
