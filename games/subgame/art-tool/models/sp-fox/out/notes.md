# Bramble · Red fox

5,480 triangles · one embedded 1024 × 1024 JPEG · 18 UV islands · 10 px gutters.
One connected body shell and two team shells (scarf and pom).
Their shared borders have identical positions and weights. Welded across the
material and UV cuts, the result is a single closed surface.

I kept the cape short over the arms and stitched it into the shoulder contours.
The scarf and pom export near white. The motion rows preview tomato and teal
team multipliers. The two snowballs are sheet props on `hold.R` only.

## Motion check

I reviewed all 21 clips. A vertex-to-surface check of the main body regions across all 876 samples estimated a peak intrusion of 19.4 mm in carry, frame 6. It does not cover in-between frames or every local fold.

The cuffs and hips still pinch in the tightest folds. I'd like a rounder thumb silhouette in the closed fist.

## File comparison

I read `refs/sp-moves.glb` and `out/sp-fox.glb` back from disk. All 42 joint names,
node transforms, parent links and inverse bind matrices match. All 21 action
names, sample times and animation values match exactly.

| Action | Source (s) | Fox (s) |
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

Matched joints in skin order

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `brow.L`, `lid.L`, `ear1.L`, `ear2.L`, `brow.R`, `lid.R`, `ear1.R`, `ear2.R`, `shoulder.L`, `arm1.L`, `arm2.L`, `hand.L`, `fingers.L`, `thumb.L`, `shoulder.R`, `arm1.R`, `arm2.R`, `hand.R`, `fingers.R`, `thumb.R`, `hold.R`, `leg1.L`, `leg2.L`, `foot.L`, `toe.L`, `leg1.R`, `leg2.R`, `foot.R`, `toe.R`, `tail1`, `tail2`, `tail3`, `mouth.L`, `mouth.R`, `tongue`.

Rebuild from this folder with `node blender.mjs make.py`.
