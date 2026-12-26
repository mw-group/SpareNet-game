# The Rule

4,246 triangles in 2 connected shells after welding UV splits. The mannequin has 3,754 triangles and the rule has 492. I kept both original base-colour JPEGs, 1024 × 1024 and 512 × 512, as in the accepted pole files. Repacking into one image would change the approved artwork. The body buffers and both images match the supplied files byte for byte. The rule is rigid on gripR. The sword and old actions are absent.

## Export checks

Blender 5.1 reimported six actions and 32 joints, including four unweighted cloth bones. All tracks use linear interpolation at 30 fps with extra keys around contacts. Root translation stays zero. All six end exactly on pole-ready. The first light and heavy start there. The second light starts on the first light at 0.98 s. The other starts are a running push, a low right knee and a fall with both soles about 50 mm up. No loops.

| Action | s | Keys per track | Slip mm | Below floor mm | Knee ° | Elbow ° | Turn ° outside hit / overall | Max yaw ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| rule-light1 | 1.36 | 129 | 1.20 | 0.49 | 42.4–92.6 | 16.4–141.4 | 56.3 / 56.3 | 11.14 |
| rule-light2 | 1.46 | 132 | 0.78 | 1.57 | 35.2–122.3 | 11.5–137.3 | 50.1 / 50.1 | 10.09 |
| rule-heavy | 1.80 | 148 | 1.51 | 2.69 | 15.7–122.1 | 17.7–141.0 | 44.9 / 59.2 | 10.41 |
| rule-run-hit | 1.36 | 132 | 1.38 | 1.66 | 3.5–137.4 | 14.7–142.2 | 40.7 / 52.6 | 10.09 |
| rule-roll-hit | 1.16 | 114 | 0.56 | 2.11 | 51.6–117.2 | 4.4–131.1 | 28.3 / 58.2 | 10.09 |
| rule-fall-hit | 1.10 | 79 | 0.34 | 4.73 | 37.1–97.8 | 62.2–146.7 | 48.8 / 48.8 | 10.09 |

I sampled the exported skin at every key, every midpoint and every frame. Slip is maximum horizontal drift during each continuous plant after adding the game step and accounting for heel and toe pivots. Floor depth includes the rule. Bends are signed. Turn is the biggest local rotation over a 30 fps frame. The collision pass checks the mesh against the staff outside the grip and the cloth bone lines against the body.

## Contact

Forward reach is relative to the root, before game travel. Peak time measures the fastest forward component on thrusts and downward component on drops. Height is at the end of the centre line. The flat rule edge reaches the floor first.

| Action | Hit s | Peak s | Contact s | Forward m | Height m |
|---|---:|---:|---:|---:|---:|
| rule-light1 | 0.50–0.66 | 0.513 | 0.58 | 3.700 | 1.250 |
| rule-light2 | 0.56–0.68 | 0.604 | 0.62 | 3.500 | 0.013 |
| rule-heavy | 0.86–0.96 | 0.868 | 0.90 | 4.200 | 1.250 |
| rule-run-hit | 0.42–0.62 | 0.525 | 0.56 | 3.700 | 1.250 |
| rule-roll-hit | 0.36–0.50 | 0.381 | 0.44 | 3.500 | 1.250 |
| rule-fall-hit | 0.02–0.10 | 0.048 | 0.07 | 0.500 | 0.016 |

The heavy hold moves less than 0.001 mm in game space from 0.44 to 0.60 s. The hips offset 66.7 mm of game travel during the last 20 ms. The fall uses a reversed grip and turns the rule in the closed hand during extraction.

## Art review

Four passes of twelve evenly spaced poses from the side, front and rear three-quarter view, plus a five-metre rear check and tip traces. I revised the planted tip, elbow paths, knee landings and the light combo handoff. The heavy recovery still covers a lot of ground in two quick foot placements. From directly behind, the shaft foreshortens enough that the shoulder and left arm carry most of the cue.
