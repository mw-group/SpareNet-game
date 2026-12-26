# The Guide

| File | Triangles | Body | Eyes | Hair | Lamp | Cord | Loose shells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw-guide.glb | 7,996 | 5,254 | 160 | 2,224 | 264 | 94 | 17 |
| sw-guide-far.glb | 1,099 | 736 | 16 | 256 | 82 | 9 | 11 |

Shell counts precede UV splits. Both files use the same 1,024 × 1,024 quality-95 JPEG with a 512 × 512 face. The dialogue model also uses a 256 × 512 PNG for `hair_cut` with 12 px between UV islands.

## Strand repair

Five single strokes replace ten bundles. Two follow the hairline past the temples and three lift away from the longer locks. Each curves across its width. Across the bind pose and five actions, the smallest measured width before the taper was 6.46 mm. The longest taper was 57.04 mm.

Only the `hair_cut` geometry, its vertex data and its PNG changed. The solid geometry and weights, JPEG, 60 bones and five actions match the approved binary data. The far file is byte-identical.

## Proof

[Six views](strands.png) show the exported GLB in `lamp` at 2.9 m. The [full frames](strands/) are 1,280 × 720 with a 576 px figure, one sample per pixel, alpha cutoff 0.5 and no antialiasing. The 3× copies repeat each pixel exactly.

A software rasterizer tested each stroke separately with mipmaps on and off. All 1,680 projections stayed connected. The tests cover the six views in bind and all actions, including a full turn in 5° steps for `lamp` and `you`.

## Limitations

A few unchanged solid lock tips still show isolated pixels at 720p. The bottom strip of the proof isolates the five masked strokes. The test uses the exported asset outside the game engine.

## Rebuild

Run `node blender.mjs make.py`, then `python3 verify.py`, `python3 angles.py`, `python3 sheet.py` and `python3 strand_proof.py`. The strand geometry and paint are in `hair.py`. Pose definitions remain in `rig.py`.
