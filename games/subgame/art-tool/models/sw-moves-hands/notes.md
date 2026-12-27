# Left hand

3,942 triangles (3,754 body, 188 sword). Two loose shells after welding UV seams, one per mesh. One 1024 × 1024 JPEG. The accepted mesh data, skin weights, texture and original bind matrices match `sw-body.glb` byte for byte.

All three clips are non-looping. Every joint has linear rotation keys at 30 fps with quarter-frame samples and extra contact keys. Root translation stays zero. Both endpoints match the first `ready` keys exactly, including the four unweighted cloth bones in `sw-moves-walk.glb`. The cloth swing follows the torso and hips by roughly 2–4 frames.

## Checks on the exported GLB

Distances are in mm and angles in degrees. Each row covers every baked sample. Turn is the largest change across one frame in parent space and world space.

| Clip | s | Samples | Toe slip | Below floor | Sword clearance | Knees | Elbows | Turn | Balance margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| receive | 1.30 | 158 | 0.001 | 0.000 | 658.1 | 48.8–66.9 | 72.7–141.0 | 27.0 / 27.6 | 75.4 |
| kindle | 1.20 | 145 | 0.001 | 0.000 | 680.8 | 45.9–58.3 | 60.6–124.4 | 14.9 / 18.7 | 83.8 |
| haul | 1.30 | 161 | 2.745 | 0.020 | 497.4 | 46.0–90.9 | 46.4–139.2 | 26.3 / 26.4 | 11.0 |

Slip measures horizontal travel of the front sole vertices from ready. There is no game travel. The balance margin estimates how far the projected centre of mass lies inside the grounded sole outline, assuming a 54 kg figure and the 1.2 kg sword.

No blade contact with the body. With `sw-lid.glb` attached to `gripL`, the shield cleared the head, chest, hips and thighs. The shield pivots around the handle during stow and is absent from the export. No cloth bone segment crossed the skinned surface.

## Hand landmarks

Metres in rig coordinates, ordered right, forward, up. The tip is the end of `fingersL`. Opening measures that bone relative to the hand.

| Clip | s | Beat | gripL | Tip | Opening |
| --- | ---: | --- | --- | --- | ---: |
| receive | 0.45 | Open | 0.000, 0.620, 1.180 | 0.014, 0.652, 1.152 | 50° |
| receive | 0.55 | Wait | 0.000, 0.620, 1.180 | 0.014, 0.652, 1.152 | 50° |
| receive | 0.62 | Close | 0.000, 0.614, 1.174 | 0.019, 0.655, 1.177 | 9° |
| receive | 0.85 | Breast | -0.081, 0.280, 1.150 | -0.060, 0.319, 1.156 | 9° |
| receive | 1.10 | Release at belt | -0.253, -0.085, 0.892 | -0.293, -0.071, 0.877 | 47° |
| kindle | 0.45 | Touch | -0.064, 0.578, 1.578 | -0.050, 0.620, 1.573 | 48° |
| kindle | 0.50 | Light | -0.064, 0.578, 1.578 | -0.050, 0.620, 1.573 | 48° |
| kindle | 0.75 | End of hold | -0.064, 0.578, 1.578 | -0.050, 0.620, 1.573 | 48° |
| haul | 0.32 | Catch | -0.050, 0.450, 1.850 | -0.036, 0.478, 1.882 | 0° |
| haul | 0.36 | Start pull | -0.050, 0.450, 1.850 | -0.036, 0.479, 1.882 | 0° |
| haul | 0.78 | End pull | -0.050, 0.450, 1.000 | -0.042, 0.490, 1.019 | 0° |
| haul | 0.86 | Release | -0.050, 0.450, 1.000 | -0.075, 0.484, 1.015 | 45° |

- **Receive** held the palm less than 0.001 mm from the target. The head dipped about 12° from the wait to the bow.
- **Kindle** kept the fingertip within 7.0 mm of the glass, with 0.013 mm drift during the hold. The skinned end cap centred at (-0.053, 0.611, 1.586), 11.5 mm from target. The head moved back 10.5 cm.
- **Haul** raised the left and right heels 41 and 71 mm at the catch. The fist descended continuously with 0.119 mm maximum lateral error. Contact intervals were also sampled at 600 Hz.

## Review

I reviewed 12 poses per action from the side, front and both three-quarter angles, plus sword-tip tracks and hand details. I adjusted the belt arc for shield clearance, lowered the lamp elbow and retimed heel contact under the pull.

The least distinct beat is the bottle closing in the hand. The single finger control suggests a 10 cm grip, but the fixed mitten mesh cannot show individual fingers wrapping or spreading.

Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`.
