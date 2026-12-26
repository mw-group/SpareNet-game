# Plumb  /  motion notes

| File | Skin | Triangles | Connected shells |
|---|---|---:|---:|
| sw-moves-plumb.glb | sw-human · 32 joints | 3754 | 1 |
| sw-line-moves.glb | sw-line · 12 joints | 188 (103 line + 85 bob) | 2 |

Shells counted after joining coincident UV splits. Both files contain the same 1024 × 1024 JPEG. The sources had different atlases, so I fitted the two weapon UV bands into unused parts of the mannequin atlas. Body UVs and decoded RGB match the reference, including an 8 px border. Positions, normals, indices, weights and inverse binds match the supplied meshes.

Play each pair together at the same local origin. Both roots stay at zero. The engine supplies travel and the external `held` mesh. At rest and on catches the ten line links and bob have local scale 0.1 with all their origins at the right grip. The falling start has the short line out.

## Export checks

All tracks have linear keys on a 30 fps timeline with subframes. I checked every key, halfway between keys and every full frame, 2,797 samples in all. Slip is maximum displacement at the planted forefoot after adding the specified game travel. Floor is the lowest skinned vertex relative to ground. Grip is the gap from gripR to line0. Joint bends are signed. Turn columns show the largest local change per frame, including cloth on the hero and excluding the hit interval on the line.

| Action | s | Slip mm | Floor mm | Grip mm | Knee ° | Elbow ° | Hero ° | Line ° | Peak speed at s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plumb-light1 | 0.96 | 1.03 | -1.05 | 3.75 | 41.6–78.0 | 30.0–144.6 | 52.1 | 58.9 | 0.372 |
| plumb-light2 | 0.96 | 0.34 | -0.36 | 1.53 | 27.8–83.9 | 61.6–134.6 | 31.1 | 56.0 | 0.393 |
| plumb-light3 | 1.16 | 0.49 | -3.24 | 2.34 | 40.0–84.7 | 4.4–141.2 | 57.5 | 45.9 | 0.478 |
| plumb-heavy | 1.50 | 2.60 | -1.29 | 3.02 | 39.5–117.8 | 52.4–146.3 | 49.5 | 58.2 | 0.777 |
| plumb-run-hit | 1.00 | 2.96 | -3.86 | 1.09 | 5.2–123.7 | 69.2–146.1 | 47.7 | 49.2 | 0.348 |
| plumb-roll-hit | 0.80 | 0.14 | -5.18 | 1.97 | 48.4–116.7 | 4.4–129.7 | 53.2 | 50.6 | 0.323 |
| plumb-fall-hit | 0.90 | 0.37 | -0.20 | 1.46 | 43.2–120.9 | 4.4–122.1 | 49.8 | 45.7 | 0.028 |
| plumb-kill | 1.60 | 1.30 | -0.73 | 1.83 | 5.2–97.2 | 62.6–148.5 | 34.7 | 46.6 | hold |
| plumb-backstab | 1.50 | 0.48 | -0.10 | 1.80 | 5.2–96.5 | 4.4–139.8 | 43.0 | 46.8 | hold |

All nine actions are one-shots. End poses and standard starts match the 28 original ready joints within 0.001 mm. Light 2 and 3 match the preceding 0.66 s catch across all 32 joints. The run opens in push-off, the roll with the right knee 0.6 mm above ground and the fall with the feet 50.5 mm up. No loop seams apply.

The longest deployed cord measures 2.984 m along the links. Blender triangle tests found contact only at the gripping hand. Cloth centre lines cleared the legs and back beyond the 22 mm attachment zone.

## Contact

Cast distances use the middle of the weight, 120 mm from its suspension ring. Sweeps use the root as centre. Floor and close strikes use the point.

- Light 1, light 3 and run reach 3.30, 3.60 and 3.50 m ahead at 0.43, 0.53 and 0.39 s.
- Light 2 sweeps −80° to +60° at 3.00 m. Heavy sweeps +170° to −170° at 3.20 m. Roll sweeps +70° to −60° at 2.90 m and 0.27 m high.
- Fall reaches 0.400 m ahead and 1.0 mm above ground at 0.05 s. The two held thrusts stay within 0.001 mm of the requested points.

I reviewed three rounds of 12-pose strips from the side, front and rear quarter. I changed the close-strike recovery, the low sweep clearance and the pivot and rewind. The heavy rewind is still the hardest part to read at phone size. Two shrinking turns fit into about eight frames.

Rebuild with `node blender.mjs make.py`. The three-view review sheets are in `tmp/final0.png` through `tmp/final2.png`.
