# Swallower of Weights · Heavy

15 new clips, 30 fps, linear interpolation with extra samples during fast changes. All 35 joints are keyed. The root retains its bind transform.

**Preserved asset** — 6,796 heavy and 5,960 light triangles (12,756 total). Each shape has 13 closed shells after welding UV splits, one body and 12 accessory pieces. One embedded 1024 × 1024 JPEG. Compared the mesh buffers, texture, skin, inverse binds, nodes and materials against the source. All are unchanged.

**Playback** — Use heavy through frame 77 of `retch`, then switch to light at frame 78 (2.60 s). The engine supplies forward travel, facing, the stream, the loose weight and the hero. The sheet previews a rightward half turn over the three steps in `notice`. The source contains both shapes in one scene. Enable one at a time.

## Runtime checks

Checked 4,119 samples at quarter-frame spacing after reading back the GLB. The worst planted-point displacement was 3.44 mm. The greatest floor penetration was 7.51 mm. Limits are 20 mm and 15 mm.

Measured sole points during support, the toe pivot during heel lift and the heel in the seated holds. Added 2.4 m of linear travel at 1.05–1.40 s in `bellyfall` and 1 m at 0.90–1.25 s in `gulp`. In `notice` support is measured in place. The engine’s turn curve is unspecified.

| Clip | Length (s) | Slip (mm) | Below floor (mm) | Arm / lower leg crossings¹ |
|---|---:|---:|---:|---:|
| weigh | 4.00 | 0.00 | 0.00 | 0 / 0 |
| notice | 2.40 | 3.44 | 2.44 | 0 / 0 |
| bellyfall | 3.50 | 2.70 | 2.24 | 0 / 0 |
| armsweep | 1.90 | 1.78 | 1.39 | 0 / 0 |
| armback | 2.10 | 1.25 | 1.06 | 0 / 0 |
| stamp | 2.00 | 2.65 | 1.70 | 0 / 0 |
| spew | 2.90 | 1.94 | 1.52 | 0 / 0 |
| gulp | 2.70 | 2.87 | 2.57 | 0 / 0 |
| hurt | 0.60 | 0.00 | 0.00 | 0 / 0 |
| shed | 1.10 | 2.82 | 1.78 | 0 / 0 |
| eat | 2.00 | 1.39 | 1.16 | 0 / 0 |
| open | 2.20 | 2.48 | 3.16 | 0 / 0 |
| killed | 1.60 | 0.73 | 0.00 | 0 / 0 |
| rise | 1.20 | 1.21 | 7.51 | 0 / 0 |
| retch | 4.00 | 1.39 | 2.56 | 0 / 0 |

¹ Number of samples with triangle intersections against the trunk. Tested the upper arms below the shoulder seam, forearms, hands, shins below the knee fold and feet. Excluded shared joint folds and loose accessories.

Signed flexion stayed positive. Knees ranged from 1.32° to 102.24° and elbows from 1.11° to 127.77°. Neither hinge reversed.

All specified junctions, including the sweep branch at frame 37.5, matched within 0.001 mm. Both loops close with less than 0.001 mm/frame difference in incoming and outgoing vertex velocity. Each pauses briefly at the join.

## Peak strike speed

World-space displacement of the striking surface centroid, measured over each quarter frame. Times indicate interval midpoints.

| Clip | Surface | HIT (s) | Peak (s) | m/s |
|---|---|---:|---:|---:|
| bellyfall | Front belly | 1.35–1.50 | 1.4125 | 24.67 |
| armsweep | Right glove | 0.95–1.20 | 1.0458 | 58.39 |
| armback | Right glove | 0.80–1.05 | 0.9125 | 51.56 |
| stamp | Left foot | 1.00–1.12 | 1.0375 | 33.92 |
| spew | Mouth | 1.35–1.75 | 1.3792 | 19.58 |
| gulp | Right glove | 1.20–1.35 | 1.2208 | 34.18 |

## Art review

I checked 12 evenly spaced samples per clip from the front, side and above the hero, plus black warning silhouettes. Revisions separated the fingers around the scale, cleared the sweep and seated poses, and let the sleeves drop at the light change.

**Limitations** — The painted mouth still reads as a small opening, especially at phone size. The rig has a jaw but no cheek or lip controls. The scale, including its needle, tilts as a single piece. The hands brace outside the knees where the heavy belly prevents a flatter grip.

## Rebuild

Run `node blender.mjs make.py proof` and then `python3 review.py` from the project folder. The Blender project and larger inspection strips stay in `tmp/`.
