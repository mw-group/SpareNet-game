# Canyon Station · Pump shotgun

| File | Triangles | Mesh objects | Closed components | Stock shells | Loose reload shells |
| --- | ---: | ---: | ---: | ---: | ---: |
| vm-shotgun-pump.glb | 27,262 | 15 | 15 | 4 | 1 |
| w-shotgun-pump.glb | 6,844 | 1 | 14 | 4 | 0 |

Both files embed the same three 4096 × 4096 JPEGs at quality 95. The material uses sRGB base colour, a +Y tangent normal and linear occlusion, roughness and metalness in R, G and B respectively. The UV layout leaves at least 20 px between charts. The receiver, wrist, stock and barrel share one surface. The view file has the 49 shared joints and no arm geometry. Each weapon vertex follows one joint.

The world model measures 0.998 m from pad to muzzle, with the grip at the origin and the barrel along Blender −Y. Both versions retain the original grip, pump travel and sight line.

The build transfers surface normals, contact occlusion and curvature from a 247,812-triangle master. It adds finer relief from the material paintings and cut details at atlas resolution. The courtyard and police arms appear only on the review sheet.

## Animation events

Times are seconds from the first sample at 30 fps. The tube stays in place. Play reload-start once, repeat reload-shell once per round, then play reload-end. Only the loose round uses stepped keys, so its return from inside the gun to below the frame stays invisible.

| Action | Length | Loop | Magazine out | Magazine in / shell seated | Ready |
| --- | ---: | :---: | --- | --- | --- |
| idle | 3.000 | Yes | — | — | Held |
| run | 0.600 | Yes | — | — | On exit |
| draw | 0.700 | No | — | — | 0.700 |
| away | 0.400 | No | — | — | — |
| fire | 0.900 | No | — | — | 0.900 |
| aim-in | 0.200 | No | — | — | 0.200 |
| aim-idle | 2.000 | Yes | — | — | Held |
| aim-fire | 0.900 | No | — | — | 0.900 |
| reload-start | 0.667 | No | — | — | — |
| reload-shell | 0.500 | Yes | — | 0.333 (frame 10) | — |
| reload-end | 0.600 | No | — | — | 0.600 |
| look | 3.000 | No | — | — | 3.000 |

Fire and aim-fire peak at frame 2. The slide starts back after frame 7, reaches the rear stop at frame 13 and closes at frame 20. Use the animated muzzle and port joints for effects.

## Art review

The support glove hides the last part of insertion. The four cuff rounds stay fixed during reloads. The world mesh has a shallower-looking receiver recess at grazing angles because it uses the shared maps for that detail.

Rebuild from the project folder with `node blender.mjs make.py`. To repeat the camera and clearance checks, run `node blender.mjs make.py quick geometry sweep allframes` after the build.
