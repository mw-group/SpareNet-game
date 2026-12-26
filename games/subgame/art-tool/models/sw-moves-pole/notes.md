# Scale beam · motion checks

4,454 triangles. Body 3,754 in 1 continuous shell, beam 700 in 4 shells after welding UV splits. The two supplied JPEGs are embedded unchanged, body 1024 × 1024 and beam 512 × 512. Preserving both original maps takes precedence over the generic single-atlas limit.

The accepted bind matrices, body vertices, UVs and weights match the source. The beam uses gripR alone. Its crosspiece is turned broadside for readability. The four unweighted cloth controls follow the trunk with a 2–4 frame delay. The front attachment lifts over the thigh in the deeper lunge and the kneeling cut.

## Playback

Blender reimported nine actions and 32 bones. Every joint has linear quaternion keys at 30 fps with extra samples through fast poses. The root is stationary. These are one-shot actions, so no loop seams apply. Ready and guard are shared poses. All standard exits and the light1 0.58 s to light2 cut match to better than 0.001 mm. Poke returns to guard. Run, roll and fall use their special entries.

The checks cover 3,399 exported poses including every key and every midpoint. Slip is maximum horizontal error at the loaded sole or toe against its world anchor, after adding uniform game travel. Body depth is penetration below the floor. Pole gap is minimum clearance. Joint ranges are signed flexion in degrees. Turn is peak local rotation per 30 fps frame, with the last column excluding intervals that overlap the blow.

| Action | s | Keys per joint | Slip mm | Body depth mm | Pole gap mm | Knee ° | Elbow ° | Turn ° | Outside HIT ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pole-light1 | 0.88 | 275 | 1.00 | 0.14 | 768.0 | 29.1–82.6 | 21.7–136.0 | 77.1 | 46.6 |
| pole-light2 | 0.92 | 279 | 0.66 | 0.60 | 670.7 | 11.8–97.7 | 17.2–136.0 | 80.1 | 51.9 |
| pole-poke | 0.94 | 261 | 0.01 | 0.01 | 1100.5 | 56.2–78.7 | 38.1–143.8 | 70.7 | 56.8 |
| pole-heavy | 1.42 | 211 | 0.65 | 0.62 | 759.6 | 43.9–128.4 | 11.2–136.0 | 35.9 | 35.3 |
| pole-run-hit | 1.10 | 156 | 0.23 | 0.46 | 759.3 | 28.0–126.1 | 91.0–146.5 | 44.2 | 44.2 |
| pole-roll-hit | 0.86 | 104 | 0.26 | 0.38 | 187.5 | 49.7–126.7 | 36.3–136.0 | 35.0 | 35.0 |
| pole-fall-hit | 1.00 | 95 | 0.42 | 0.34 | 16.6 | 48.1–130.5 | 12.7–136.0 | 45.8 | 45.8 |
| pole-kill | 1.60 | 168 | 0.72 | 0.74 | 505.6 | 50.5–105.9 | 5.2–136.0 | 39.1 | 39.1 |
| pole-backstab | 1.50 | 155 | 0.72 | 0.75 | 787.3 | 33.4–91.4 | 42.4–147.9 | 41.8 | 40.9 |

Triangle checks found no beam intersections outside the closed right hand. The cloth bone segments cleared the legs and back beyond their 5 mm attachment zones. Joint bends stayed positive and below 150°. The seven blows reached peak point speed inside HIT at 0.322, 0.270, 0.374, 0.668, 0.512, 0.280, 0.034 s respectively.

The measured point is 1.70 m along gripR with game travel included. The supplied weapon’s tip vertex is 3 mm off that axis. Its worst distance from the specified thrust line in HIT was 3.11 mm. During the first thrust's 0.12–0.26 s preparation, the axial point moved 1.30 mm in world space.

## Point paths

**pole-light1** reaches 3.300 m at 0.38 s. The two-frame hold drifts 0.001 mm. HIT line error is 1.00 mm.

**pole-light2** reaches 3.600 m at 0.32 s. The two-frame hold drifts 0.001 mm. HIT line error is 1.15 mm.

**pole-poke** reaches 2.514 m at 0.424 s. The two-frame hold drifts 0.000 mm. HIT line error is 0.49 mm.

**pole-heavy** traces a 2.90 m diameter at 0.91 m. Maximum HIT radius error is 0.25 mm and vertical error is 0.55 mm.

**pole-run-hit** stays within 0.30 mm of the 1.25 m line through HIT with 3.20 m of travel.

**pole-roll-hit** keeps the point at 0.315–0.362 m during HIT.

**pole-fall-hit** starts with 0.050 m under the feet. The lowest point of the weapon is 0.017 m above the ground.

**pole-kill** first crosses the target at 0.60 s, 1.100 m forward and 1.000 m high. After penetration the point moves at most 0.06 mm through 1.05 s.

**pole-backstab** first crosses the target at 0.55 s, 1.000 m forward and 1.150 m high. After penetration the point moves at most 0.03 mm through 1.00 s.

## Review

I reviewed 12 evenly spaced poses per action from the side, front and rear three-quarter view over three passes. The main revisions were the landing wrist, the sweep recovery, rear-foot support and the free elbow. The sheet fits the complete beam into each frame, so the crop changes with reach. Gold marks the active interval.

The overhead grip still bends the wrist noticeably on the kneeling landing. At 5 m directly behind the player, the point is foreshortened, so the lunges rely on the shoulders and rear leg to read. The cloth checks cover bone paths only until cloth is skinned.
