# The Paving

2,784 triangles in two separate shells. The man is one continuous surface and the slab is the other. One embedded 1024 × 1024 JPEG. The first 363,496 binary bytes, all mesh data, inverse binds, node transforms, materials and texture are identical to the reference. Only the thirteen new actions are included.

## Playback

30 fps, linear interpolation, 21 keyed bones per clip. Root travel is zero. The audit sampled 2,592 poses including every frame, all extra keys and quarter frames. Slip is the upper bound on horizontal travel of a planted toe, including the heel roll and the game's 600 mm advance from 0.95 to 1.20 s. Floor values exclude the pit during burial and emergence. The last two columns count sampled poses with triangle crossings against the torso by a limb or against the stone by the body.

| Clip | Seconds | Slip mm | Floor min mm | Limb / torso | Body / stone |
|---|---:|---:|---:|---:|---:|
| tremble | 1.20 | pit | pit | 0 | 0 |
| heave | 1.70 | 1.95 | -2.6 | 0 | 0 |
| pinned | 3.10 | pit | pit | 0 | 0 |
| slab | 3.00 | 0.48 | -0.6 | 0 | 0 |
| edge | 1.60 | 4.12 | -3.3 | 0 | 0 |
| shell | 0.90 | 0.31 | -5.2 | 0 | 0 |
| notice | 0.90 | 0.13 | -0.3 | 0 | 0 |
| hurt | 0.50 | 1.43 | -1.3 | 0 | 0 |
| hurt-lies | 0.40 | pit | pit | 0 | 0 |
| open | 2.20 | 0.33 | -4.6 | 0 | 0 |
| killed | 1.60 | 0.00 | -4.1 | 0 | 0 |
| rise | 1.10 | 0.72 | -4.5 | 0 | 0 |
| die | 3.00 | 0.07 | -4.5 | 0 | 0 |

Signed bend ranged from 16.1° to 117.6° at the knees and 15.1° to 143.0° at the elbows. Zero is straight. The largest pose join difference was 0.0001 mm per coordinate. The five returning actions have stationary first and last subkeys, with a maximum difference of 0.0000 mm.

## Strikes

- **Heave** peaks at the stone centre during 0.200–0.208 s at 10.60 m/s.
- **Slab** peaks at the stone centre during 1.192–1.200 s at 42.10 m/s. Contact is at 1.200 s, 1.900 m forward with the underside at 0.00 mm. It stays down through 2.400 s.
- **Edge** peaks at the leading corner during 0.767–0.775 s at 57.79 m/s. At 0.780 s the corner is 1.800 m forward and 1.100 m high.

## Staging

The overhead warning reaches 3.00 m at 0.55 s, measured to the slab centre. The perspective check uses a camera 6 m away and 3.425 m high, looking over a 1.8 m hero 2.5 m in front of the actor. The prone clips and the burials retain the depth of the original pit. The sword gesture assumes an external blade.

No local skin folds crossed in the sampled poses.

## Limits

The high lift still stretches the shoulder texture. The rig has no lids or finger bones, so the blink and squeeze are head and wrist accents.

Rebuild with `node blender.mjs make.py`, then run `python3 review.py` to read the GLB and regenerate this report and the sheet. The 12-sample front, profile and elevated strips are in `tmp/strip-*.png`. Perspective checks are in `tmp/hero*.png`.
