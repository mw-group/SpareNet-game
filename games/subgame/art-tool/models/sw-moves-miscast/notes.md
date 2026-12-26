# The Miscast · Motion delivery

20 new clips, 30.75 s total. 30 fps with linear subframe keys. All 19 joints have translation, rotation and scale in every clip. The three 0.45 s recoils end at frame 13.5.

**Source preserved** — 2,994 triangles, 14 connected shells after welding UV splits, one embedded 1024 × 1024 JPEG. The original geometry, weights, UVs, normals, inverse binds and image payload match byte for byte. Node transforms, material names and unlit settings also match.

## Playback checks

Decoded the delivery at all 3,614 keyed poses, including every full frame, plus 3,594 midpoints. All distances use metres unless marked otherwise.

- Root displacement 0.000 mm. Deepest floor penetration 0.40 mm.
- Added the specified uniform forward travel before measuring each planted sole and arm tip. Worst movement was 8.71 mm for pounce, 1.88 mm for snap and 3.72 mm for snap-long. The test follows each cap vertex while the mean cap height is within 2 mm of the floor for at least half a frame.
- Zero limb-to-trunk triangle crossings at sampled poses. Maximum bend 134.5° from straight. The largest link-end mismatch was 0.0009 mm on keys and 3.93 mm between keys, inside the continuous joint skin.
- Maximum skinned vertex difference across the form, heap, kill and return joins was 0.00005 mm. The 11 return motions close with a speed difference of 0.0000 mm/s. The remaining nine are transitions or terminal actions.
- Pounce folds from 1.00 × 1.42 to 0.52 × 0.76 in height × depth. The 1.2 m flight target uses the frame centre, which reaches 1.20 m.
- All open poses hold inside radius 0.895 m from 0.35 to 1.55 s. Mean seed vertex height is 0.248 m. The sword and attacker stay external to the creature.

## Peak striking speed

Times are midpoints of the fastest interval, measured with game travel. The two time columns use every baked key and the 30 fps game samples respectively. Paired strikes use the left tip.

| Action | Point | Hit window (s) | Keys (s) | Game (s) | Game (m/s) |
|---|---|---:|---:|---:|---:|
| pounce | L tip | 0.85–1.10 | 0.8979 | 0.8833 | 35.14 |
| snap | L tip | 0.50–0.62 | 0.5229 | 0.5167 | 25.31 |
| snap-long | L tip | 0.50–0.62 | 0.5229 | 0.5167 | 23.68 |
| topple | L tip | 1.25–1.32 | 1.2501 | 1.2500 | 55.85 |
| stamp | R sole | 0.90–1.02 | 0.9146 | 0.9167 | 23.09 |
| sweep | R tip | 0.95–1.25 | 1.0729 | 1.1167 | 52.94 |
| lash | L tip | 0.75–0.90 | 0.7854 | 0.7833 | 37.99 |

The two claps close 1.50 m ahead at 0.51 m high. Topple reaches 3.30 m. Sweep traces a 3.90 m radius at 0.90 m high. Lash reaches 4.30 m ahead.

## Art review

Reviewed 12 evenly spaced views per action from the front, side and above the traveller, plus the seven black warnings. The camera sits 6 m out, behind the 1.8 m traveller at 2.5 m. The sheet refits the longest reaches for readability.

The thinnest edge of sweep is hard to see head-on. The wound pose carries the warning. Some loose bars touch or overlap briefly as they knock back into place.

Rebuild with `node blender.mjs make.py` followed by `python3 publish.py`. The three-angle strips are in `tmp/review-*.png`.
