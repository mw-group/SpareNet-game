# Hand scale · locomotion

4,454 triangles across 5 connected shells after welding UV splits. The mannequin has 3,754 triangles in one shell. The supplied beam has 700 in four.

The two original Base Color JPEGs are embedded unchanged, 1024 × 1024 for the mannequin and 512 × 512 for the beam. This keeps the accepted UVs and colours intact and exceeds the general one-texture target. Both materials use KHR_materials_unlit.

## Motion checks

Blender 5.1 reimported 11 actions on 32 bones. All have linear keys at 30 fps with subframe samples. The root stays at zero. All seven travelling loops retain the exact hip and leg channels and timing of the accepted walk file.

Checked 2,637 poses across all keys and quarter frames. Slip bounds the horizontal travel of each sole vertex while it stays within 1 mm of the floor, including across the loop boundary, after adding game travel. Depth is the deepest body vertex below the floor. Clearance is the lowest part of the entire pole. Turns are peak local and world rotation over one frame, measured every 0.2 frames.

| Action | Seconds | Slip mm | Depth mm | Clearance m | Knee ° | Elbow ° | Turn ° local / world |
|---|---:|---:|---:|---:|---:|---:|---:|
| pole-ready | 3.00 | 0.01 | 0.00 | 0.773 | 48.7–59.4 | 97.7–125.4 | 0.5 / 0.6 |
| pole-idle | 4.00 | 0.00 | 0.00 | 0.050 | 20.8–43.3 | 21.5–56.3 | 3.3 / 5.6 |
| pole-walk | 1.00 | 3.37 | 0.04 | 0.786 | 12.4–64.1 | 46.1–120.5 | 15.4 / 18.8 |
| pole-jog | 0.68 | 3.08 | 0.24 | 0.518 | 16.3–115.6 | 69.5–120.5 | 30.0 / 31.8 |
| pole-run | 0.60 | 3.32 | 0.02 | 0.521 | 18.3–142.1 | 59.8–126.8 | 37.2 / 35.1 |
| pole-strafeL | 0.80 | 9.10 | 0.09 | 0.722 | 38.6–92.5 | 109.9–129.0 | 18.7 / 11.2 |
| pole-strafeR | 0.80 | 8.93 | 0.10 | 0.722 | 36.1–90.9 | 109.4–130.3 | 18.1 / 11.2 |
| pole-back | 0.84 | 1.81 | 0.04 | 0.746 | 39.2–80.9 | 104.0–129.5 | 14.6 / 15.0 |
| pole-guard | 3.00 | 0.00 | 0.00 | 1.083 | 51.1–68.0 | 122.5–138.7 | 0.6 / 0.4 |
| pole-guard-walk | 0.92 | 3.01 | 0.08 | 1.056 | 40.0–86.5 | 122.5–138.7 | 14.4 / 17.6 |
| pole-toss | 0.72 | 0.05 | 0.02 | 0.788 | 42.9–68.7 | 38.9–143.9 | 53.6 / 57.7 |

- All ten loops match exactly in position and rotation at the seam. Peak joint velocity mismatch is 0.00048 m/s.
- Ready starts on the first pose of pole-light1. The tip moves at most 7.28 mm from its start. Minimum tip height is 0.632 m in jog and 0.624 m in run.
- Toss matches ready at both ends. At frame 9 the left grip is 1.593 m high and 0.504 m ahead of the shoulder. Pole tip drift stays below 0.08 mm.
- Triangle checks found no pole intersections outside the right fist. The four unweighted cloth bones follow with 2–4 frames of delay. Their centre lines cleared the skinned body.

## Art review

Three passes of twelve poses per view covered the side, front and rear three quarters. I rebuilt the free arm in the run, lifted the walking beam clear of the shoulder and opened the hand arc past the hip. I also checked the jog from 5 m behind.

Idle is the compromise. With a fixed grip 0.60 m from the butt and 0.05 m of clearance, the fist sits at 0.65 m. That puts more drop in the right shoulder than I would like in a relaxed stance.

## Rebuild

Run `node blender.mjs make.py` from the project folder. The working Blender file and inspection renders go to `tmp/`. To regenerate just the contact sheet after the build, run `python3 dailies.py sheet`.
