# The Trimmer · Motion set

2,400 triangles · 1,210 welded vertices · 5 closed shells (body and four blades) · one 512 × 512 JPEG · 22 bones.

The GLB keeps the original mesh, UVs, skin weights, JPEG and inverse binds byte for byte. Nodes, default stance and material are unchanged. Only the ten new actions are present. All use linear keys at 30 fps, with quarter-frame samples and extra keys at contacts. The root stays fixed at zero.

## Playback checks

I sampled the exported skin at every eighth of a frame and at the keyed times, 3,866 samples in all. Slip is the largest travel of a sole point during an authored plant, including the game's linear step. The floor column gives the lowest skinned vertex. Negative values are below the floor.

| Action | Seconds | Slip (mm) | Floor (mm) | Knee bend | Elbow bend |
| --- | ---: | ---: | ---: | ---: | ---: |
| notice | 0.50 | 0.05 | -0.03 | 26.7–40.3° | 89.5–89.9° |
| clip | 1.50 | 2.27 | -1.83 | 33.7–114.9° | 3.2–94.8° |
| clip2 | 1.70 | 0.62 | -2.33 | 22.2–116.4° | 1.8–110.9° |
| snip | 1.80 | 3.40 | -3.21 | 33.7–125.6° | 2.7–110.1° |
| tidy | 2.60 | 0.33 | -6.17 | 33.7–119.9° | 2.3–103.1° |
| hurt | 0.35 | 0.24 | -0.20 | 33.7–71.5° | 62.0–89.9° |
| open | 2.20 | 0.04 | -4.82 | 33.7–119.8° | 0.6–89.9° |
| killed | 1.60 | 0.00 | +0.11 | 48.4–48.7° | 3.2–71.5° |
| rise | 0.80 | 0.19 | -0.18 | 28.3–120.2° | 15.8–95.6° |
| die | 2.40 | 0.02 | -3.94 | 33.7–125.3° | 86.1–106.2° |

No non-adjacent triangle crossings were detected, including limb against trunk. The IK poles guide knee and elbow direction. No joint flipped through straight. The largest change in bend-plane direction between samples was 27.3°.

The five actions that return to their starting guard match in pose and speed, with zero velocity on both sides of the seam. The first pose of `clip2` matches `clip` at 0.78 s. The `open` → `killed` → `rise` handoffs match, and `rise` ends at the first pose of `snips`. The final pose of `die` stays on its side.

## Strikes

Speeds use the fastest striking blade tip including the game's travel. Reach is measured from the stationary root.

| Action | Warning width | Game step | HIT | Peak time | Peak speed |
| --- | ---: | --- | --- | ---: | ---: |
| clip | 2.14 m | 1.8 m at 0.36–0.62 s | 0.62–0.72 s | 0.669 s | 25.71 m/s |
| clip2 | 1.21 m | 0.7 m at 0.25–0.45 s | 0.45–0.55 s | 0.502 s | 28.39 m/s |
| snip | 1.86 m | 2.0 m at 0.36–0.66 s | 0.66–0.76 s | 0.677 s | 32.45 m/s |

The guard spans 0.70 m. At 0.70 s both pairs in `clip` close 1.600 m ahead at 1.000 m height. In `snip` the right pair sweeps from 0.800 to 1.290 m at 1.792–1.809 m reach. The small object in `tidy` and the opponent's sword in `killed` are implied by the performance.

## Art review

Three passes covered the front, profile and over-the-shoulder views. I adjusted the rising cut, separated the crossing blades, lowered the seat and narrowed the final fold. The last pose still leaves a little air between the elbows and knees. At distance the fine cuts in `tidy` are easier to read in profile.

## Rebuild

Run `node blender.mjs make.py` from the project folder, then `python3 -B plates.py` for the unlit sheet. The separate `python3 -B plates.py study` command renders the three review angles into `tmp/proof`. The supplied motion script imports a missing helper module. Local `rig.py` supplies the vector and IK functions, and the original GLB supplies the exact guard keys.
