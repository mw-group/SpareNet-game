# The Miscast · Side travel

2,994 triangles across 13 closed shells (12 body, 1 seed). One embedded 1024 × 1024 JPEG. The mesh, skin, inverse bind matrices and image bytes match `refs/sw-miscast.glb`. The hierarchy, rest transforms and unlit materials are unchanged.

Only the six loops below are included. All 19 bones have linear translation, rotation and scale keys at 30 fps with extra subframe samples. Root translation stays at zero. Left travels along exported +X.

| Loop | Frames | s | X m/s | X m/loop | Slip mm | Sole gap mm | Knee | Elbow | Wrist | Seam Δv mm/s |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|
| creeps-left | 27 | 0.90 | +1.6 | +1.44 | 0.0002 | 617 | 39.1–85.2° | 23.5–81.6° | 18.6–52.7° | 0.095 |
| creeps-right | 27 | 0.90 | -1.6 | -1.44 | 0.0002 | 617 | 43.5–85.6° | 23.9–81.4° | 15.1–52.5° | 0.146 |
| stalks-left | 48 | 1.60 | +1.0 | +1.60 | 0.0003 | 327 | 8.9–63.4° | 29.8–48.2° | 15.6–35.2° | 0.123 |
| stalks-right | 48 | 1.60 | -1.0 | -1.60 | 0.0003 | 327 | 8.8–61.8° | 28.7–45.5° | 15.7–33.1° | 0.184 |
| sways-left | 39 | 1.30 | +1.2 | +1.56 | 0.0002 | 607 | 5.6–84.1° | 25.4–48.5° | 12.6–38.1° | 0.088 |
| sways-right | 39 | 1.30 | -1.2 | -1.56 | 0.0002 | 607 | 10.7–83.8° | 25.6–47.6° | 13.2–40.1° | 0.110 |

## Playback checks

- Tested 1,868 poses from the exported GLB at eighth-frame intervals and extra key times. No triangle crossings or knee or elbow reversals. Angles measure bend from straight. At least one sole touches throughout. Floor error stays below 0.001 mm.
- Slip bounds the travel of every sole vertex over its full plant with game motion added, sampled at least 16 times per frame. The low form’s planted front tips move at most 0.072 mm. Gap is the minimum lateral clearance between sole edges.
- First and last key values match exactly. Seam Δv is the largest change in vertex velocity across the join. Each 0.16 s blend from frame zero of `crouches`, `towers` or `spreads` into its moving loop passed 41 floor and intersection checks.
- The sheet shows 12 equal phases per view. The camera looks over a 1.8 m hero standing 2.5 m in front. The black row shows moving poses. These loops have no held warnings, strikes or HIT times.

**Remaining limitation** — In the raised hero view, the low form’s rear feet briefly disappear behind the ribs at full reach. The planted front tip carries the direction there.

Rebuild with `python3 -B make.py`. It calls `node blender.mjs make.py` for the Blender bake, then `python3 -B finish.py` for the checks and sheet.
