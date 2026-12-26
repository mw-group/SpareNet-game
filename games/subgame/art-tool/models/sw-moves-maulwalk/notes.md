# Maul movement

**4,448 triangles** · 3,754 body and 694 maul · **2 connected shells**, one per mesh · **1024 × 1024 JPEG**, one embedded base colour.

The meshes, atlas and 32-joint bind are byte-for-byte matches to the static data in `sw-moves-maul.glb`. I checked the body against `model.py` and the 25 kg tool against `sw-maul.glb` in gripR space. Only the eleven new clips are present. Blender reimport confirmed their lengths at 30 fps.

## Export checks

All 32 bones have linear rotation keys in every clip. Only the hips translate. The root stays fixed. I sampled 1,297 keyed poses and checked 2,583 poses including the in-between samples. The ten loops have identical first and last transforms. The final column gives the largest difference in joint velocities across each loop boundary.

| Clip | s | Keys per track | Slip mm | Below floor mm | Knee ° | Elbow ° | Max turn °/frame | Seam m/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| maul-ready | 3.00 | 93 | 0.01 | 0.00 | 47.4–61.1 | 76.8–93.0 | 0.7 | 0.00008 |
| maul-idle | 4.00 | 123 | 0.00 | 0.00 | 20.6–39.6 | 49.7–128.5 | 3.3 | 0.00009 |
| maul-walk | 1.00 | 123 | 5.04 | 0.14 | 18.0–66.9 | 41.7–84.2 | 14.5 | 0.00014 |
| maul-jog | 0.68 | 105 | 4.47 | 0.30 | 13.7–117.8 | 72.1–110.9 | 31.2 | 0.00011 |
| maul-run | 0.60 | 147 | 3.65 | 0.29 | 18.3–142.1 | 13.5–113.6 | 37.6 | 0.00032 |
| maul-strafeL | 0.80 | 123 | 6.24 | 0.11 | 41.1–99.5 | 76.6–112.3 | 19.0 | 0.00009 |
| maul-strafeR | 0.80 | 123 | 9.67 | 0.11 | 42.8–97.8 | 73.8–106.4 | 17.9 | 0.00014 |
| maul-back | 0.84 | 129 | 9.83 | 0.04 | 43.6–83.0 | 76.2–102.2 | 14.9 | 0.00019 |
| maul-guard | 3.00 | 93 | 0.00 | 0.00 | 51.5–70.3 | 77.3–100.9 | 0.5 | 0.00008 |
| maul-guard-walk | 0.92 | 141 | 7.41 | 0.08 | 40.0–86.5 | 78.4–100.9 | 14.4 | 0.00005 |
| maul-toss | 0.72 | 97 | 0.02 | 0.03 | 45.3–69.2 | 22.9–140.1 | 50.9 | — |

Slip bounds each sole vertex’s horizontal drift during continuous contact within 5 mm of the floor. The check adds game travel over two cycles, including the wrap, with moving feet sampled every 1/50 frame. Knee and elbow angles are signed flexion. Turn is measured in parent space over 1/30 s.

- The foot targets and timing come from `sw-moves-walk.glb`. I added up to 12 mm of clearance to the strafe toes after push-off and solved the knees again under the loaded hips.
- Every ready and toss endpoint matches the first pose of `maul-light1` exactly. At 0.30 s the left fist is 1.71 m high and moving forward at 10.0 m/s.
- The idle maul stays within 0.04 mm of its planted position with 0.50–0.51 mm ground clearance. In the run, the head centre at 1.32 m along the haft sweeps 0.21–0.30 m above ground.
- No body–maul triangle intersections outside the gripping hand. The left fist centre stays at least 0.33 m from the haft axis. The four unskinned cloth bones follow delayed drivers and their segments clear the body at every sample.

## Art review

I reviewed twelve poses per action from the side, front and rear three-quarter views over four passes. I reworked the free arm’s backswing, raised the guard to chin height and softened the jog’s rebound. The idle grip is the main compromise. The fixed 25 cm butt projects above the closed fist, so the hand braces the upper grip just below the cap.

Rebuild with `node blender.mjs make.py`. The editable actions are in `tmp/motion.blend`.
