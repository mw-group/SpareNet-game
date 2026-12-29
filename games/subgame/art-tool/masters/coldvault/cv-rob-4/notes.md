# Driver

| Model | Triangles | Loose shells | Embedded maps |
| --- | ---: | ---: | --- |
| Master | 33,893 | 166 | body and head, 4096 × 4096 each |
| Far | 8,859 | 82 | one combined 1024 × 1024 set |

Each set has base colour, tangent normal (+Y) and occlusion / roughness / metal (RGB) as quality 95 JPEGs. Shells count connected components after joining identical positions across UV seams. Standing height with helmet is 1.780 m.

## Rig check

`verify.py` compared both GLBs with `refs/cv-moves.glb`. All 40 bone names, hierarchy, bind transforms and joint order match in both. All 42 master action names and durations match exactly, including the two zero-duration aim poses. All channel targets, sample times and values match. The far file has no actions.

Applying the shared rig at 1,551 key times to each model showed no separation across UV seams.

## Review

I reviewed two moments per clip with a test rifle on `hold.R`. The prop is only for review. It can cross the figure in clips meant for other equipment. The shoulder folds compress in high reaches and the nape still looks chunky up close. A rest-pose 4 mm clearance test using triangle-centre rays passed. It cannot rule out edge contacts or clipping between sampled poses.

The sheet shows lit and colour-only turnarounds, then run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.
