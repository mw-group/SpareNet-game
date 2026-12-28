# Biscuit · Snowball Fight

5,494 triangles in total. `body` has 4,948 and `team` has 546. Both use the same 1024 × 1024 JPEG with unlit base colour. The atlas has 11 px between chart boxes.

After joining UV splits by position, `body` has 1 continuous shell and `team` has 2 (scarf and pompom). Their matching boundaries form 1 closed surface when welded across materials. The leather keeper joins the collar to the back of the neck. No lining is hidden underneath.

The sheet shows the neutral wool multiplied by tomato red and teal. No snowball is included in the character.

## Motion review

I reviewed all 21 actions and checked all 876 sampled frames for intersections. The rest mesh passes. Some poses exceed the 2 cm limit, including paw contact with the ear, tail and muzzle. Approximate depths from the surface check include `glad` F19 (~7.6 cm), `walk` F03 (~6.4 cm), `sad-2` F49 (~4.7 cm). Elbows and knees pinch in extreme poses, and blinks leave a narrow slit.

## File comparison

I read `refs/sp-moves.glb` and `out/sp-dog.glb`. All 42 joint names, their order, rest transforms, hierarchy and inverse bind matrices match. The 21 action names, channel targets, timestamps and sampled values match exactly at 30 fps.

| Action | Reference (s) | Dog (s) | Samples |
| --- | ---: | ---: | ---: |
| idle | 2.4 | 2.4 | 73 |
| walk | 0.8 | 0.8 | 25 |
| run | 0.5 | 0.5 | 16 |
| knead | 1.2 | 1.2 | 37 |
| carry | 2.0 | 2.0 | 61 |
| carry-run | 0.5 | 0.5 | 16 |
| aim | 1.0 | 1.0 | 31 |
| throw | 0.7 | 0.7 | 22 |
| throw-big | 1.3 | 1.3 | 40 |
| hit | 0.5 | 0.5 | 16 |
| fall-back | 1.1 | 1.1 | 34 |
| fall-front | 1.1 | 1.1 | 34 |
| up | 1.0 | 1.0 | 31 |
| up-front | 1.0 | 1.0 | 31 |
| dizzy | 2.0 | 2.0 | 61 |
| dodge | 0.6 | 0.6 | 19 |
| slide | 1.0 | 1.0 | 31 |
| glad | 2.4 | 2.4 | 73 |
| glad-2 | 2.0 | 2.0 | 61 |
| sad | 2.8 | 2.8 | 85 |
| sad-2 | 2.6 | 2.6 | 79 |

### Matching bones in skin order

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `brow.L`, `lid.L`, `ear1.L`, `ear2.L`, `brow.R`, `lid.R`, `ear1.R`, `ear2.R`, `shoulder.L`, `arm1.L`, `arm2.L`, `hand.L`, `fingers.L`, `thumb.L`, `shoulder.R`, `arm1.R`, `arm2.R`, `hand.R`, `fingers.R`, `thumb.R`, `hold.R`, `leg1.L`, `leg2.L`, `foot.L`, `toe.L`, `leg1.R`, `leg2.R`, `foot.R`, `toe.R`, `tail1`, `tail2`, `tail3`, `mouth.L`, `mouth.R`, `tongue`.

### Rebuild

Run `python3 make.py` here. It runs `node blender.mjs make.py` for the model, texture, rig and unlit renders, then assembles the sheet with Pillow.
