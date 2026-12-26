# The Guide

| File | Triangles | Body | Eyes | Hair | Lamp | Cord | Loose shells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw-guide.glb | 7,997 | 5,238 | 160 | 2,241 | 264 | 94 | 35 |
| sw-guide-far.glb | 1,100 | 736 | 16 | 257 | 82 | 9 | 26 |

Shell counts precede UV splits. In the near body, the face, neck, robe, sleeves and hands form one surface. The lower legs and sash ends add four shells. The hair has a crown, 15 solid locks and eight masked wisps. The far model uses painted eyes and simpler hands.

Both files embed the same 1,024 × 1,024 quality-95 JPEG. The face occupies a 512 × 512 square. Mirrored parts and some locks reuse paint. Distinct regions have at least 9 px of separation. The near model also uses a 256 × 512 PNG for the wisps, with 12 px between regions.

## Rig and checks

The 60-bone rig has five one-frame poses. The skirt branches share a waist pivot and the ribbons share their first pivot. The sash sweeps to the viewer’s right as drawn. The `knot` bone under `hips` drives `cord`. The `flame` bone under `lamp` marks the light centre. The toes reach zero in bind at 1.720 m tall. Flat feet reach zero in `stand`.

The largest of 22 facial landmark errors were 0.96% of head height in front and 1.07% in profile. Solid locks have 12–19 rings and turn at most 14.7° between segments. Both models passed body self-intersection and lantern clearance tests in bind and all five poses.

## Remaining limitations

The fingertips, cuff edges and some flyaways still show facets close up. The eyelids and tapered tips fall below 6 mm. The eye caps meet the lids, and hair roots and wisps pass into adjoining surfaces. The 6 mm separation rule is therefore not met everywhere.

## Rebuild

Run `node blender.mjs make.py`, then `python3 verify.py`, `python3 angles.py` and `python3 sheet.py`. The pose definitions are in `rig.py`.
