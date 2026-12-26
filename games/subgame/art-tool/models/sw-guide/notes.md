# The Guide

| File | Triangles | Body | Eyes | Hair | Lamp | Cord | Loose shells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw-guide.glb | 7,998 | 5,254 | 160 | 2,226 | 264 | 94 | 22 |
| sw-guide-far.glb | 1,099 | 736 | 16 | 256 | 82 | 9 | 11 |

Shell counts precede UV splits. In the dialogue model the face, neck, robe, sleeves and hands form one continuous surface. The lower legs and sash ends add four shells. Eight sheets per side share one solid hair surface from parting to tips. Ten masked wisps soften the silhouette. The distance model has painted eyes and omits the wisps.

Both files embed the same 1,024 × 1,024 quality-95 JPEG with a 512 × 512 face. The minimum spacing between distinct texture regions is 9 px for dialogue and 10 px for distance. The dialogue model also uses a 256 × 512 PNG for `hair_cut` with 12 px spacing.

## Fit and checks

The collar has 24 segments. The front sleeve gaps are closed in `lamp`. The feet are 12% smaller with slimmer ankles. The right toes reach zero and the left toes hang 21 mm higher. Both feet reach zero in `stand`. Bind height is 1.720 m.

Both exports passed skinning and lantern clearance checks with 60 bones and five one-frame poses. The solid hair has no self-intersections in bind or any pose. Maximum facial landmark errors are 0.96% of head height in front and 1.07% in profile.

## Remaining limitations

Some flyaways and the long tapered ends still look angular up close. The 6 mm rule is not met everywhere. The lids and tapered tips narrow below it, the eye surfaces meet the lids, and the masked wisps cross the solid hair.

## Rebuild

Run `node blender.mjs make.py`, then `python3 verify.py`, `python3 angles.py` and `python3 sheet.py`. Pose definitions are in `rig.py`.
