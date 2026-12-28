# Sunruff · winter lion

5,490 triangles. One 1024 × 1024 JPEG for unlit base colour. The 22 UV charts cover 77.9% of the atlas with 10 px gutters. Four influences maximum.

The body has 1 connected shell. The team mesh has 3 loose shells for the scarf and two earmuff puffs. The matching edges share positions and weights. Welding the material boundaries gives 1 continuous closed surface. The teal scarf keeper stays untinted.

## Motion check

Read both GLBs after export. All 21 action names and durations match. The original sampled channels, hierarchy, rest transforms and inverse bind matrices match byte for byte in the binary streams.

| Action | sp-moves (s) | sp-lion (s) |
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

All 42 bone names match in order, with none missing or added.

‘root’, ‘hips’, ‘spine’, ‘chest’, ‘neck’, ‘head’, ‘jaw’, ‘brow.L’, ‘lid.L’, ‘ear1.L’, ‘ear2.L’, ‘brow.R’, ‘lid.R’, ‘ear1.R’, ‘ear2.R’, ‘shoulder.L’, ‘arm1.L’, ‘arm2.L’, ‘hand.L’, ‘fingers.L’, ‘thumb.L’, ‘shoulder.R’, ‘arm1.R’, ‘arm2.R’, ‘hand.R’, ‘fingers.R’, ‘thumb.R’, ‘hold.R’, ‘leg1.L’, ‘leg2.L’, ‘foot.L’, ‘toe.L’, ‘leg1.R’, ‘leg2.R’, ‘foot.R’, ‘toe.R’, ‘tail1’, ‘tail2’, ‘tail3’, ‘mouth.L’, ‘mouth.R’, ‘tongue’.

The sheet previews teal and red tints. The GLB keeps the scarf and earmuffs neutral for the team colour multiplier.

## What still bothers me

The wrists flatten in fast throws and a few outer curls look angular in profile. The contact check found no penetration over 2 cm between tested regions at the sampled frames. It can miss local folds and contact between frames.
