# Canyon Station · Carbine and crew

All four files use metres, Y up and a single unlit base colour. The carbine is 764 mm long. The world pivot sits inside the pistol grip. The view origin is the eye. Fit the chosen arms by matching all 49 joint names to the view weapon and playing its animation. The arm files contain no clips.

| Model | Triangles | Closed shells | Embedded JPEG | Max influences |
|---|---:|---:|---|---:|
| vm-rifle-carbine | 3,608 | 14 | carbine · 1024 × 1024 | 1 |
| w-rifle-carbine | 712 | 13 | carbine · 1024 × 1024 | — |
| arms-police | 5,052 | 3 | arms · 1024 × 1024 | 2 |
| arms-robber | 4,720 | 2 | arms · 1024 × 1024 | 2 |

Shell counts ignore splits at UV seams and hard normals. Each pair shares the same JPEG bytes. The two sleeves include their hands and all five digits. The police watch case is separate. The world weapon has one mesh and no armature.

## Animation

Events use zero-based frames at 30 fps. Ready marks the first settled, usable pose. Every clip starts and ends at the hip idle pose.

| Action | Seconds | Loop | Mag out | Mag in | Ready |
|---|---:|:---:|---:|---:|---:|
| idle | 3 | yes | — | — | 0 |
| run | 0.6 | yes | — | — | — |
| draw | 0.7 | no | — | — | 21 |
| away | 0.4 | no | — | — | — |
| fire | 0.433 | no | — | — | 12 |
| aim-in | 0.2 | no | — | — | 3 |
| aim-idle | 2 | yes | — | — | 6 |
| aim-fire | 0.733 | no | — | — | 15 |
| reload | 2.4 | no | 17 | 46 | 62 |
| reload-empty | 3.033 | no | 17 | 46 | 85 |
| look | 3 | no | — | — | 90 |

The magazine clears the well at frame 17 (0.567 s) and seats at frame 46 (1.533 s). Its visible mesh is reused through an off-screen exchange. On reload-empty the support hand draws back the operating handle at frames 62–68 and the carrier returns by frame 73. The muzzle and port joints are attachment points.

To keep the common endpoints, aim-in reaches alignment at frame 3 and returns. For uninterrupted aiming use frames 6–54 of aim-idle. Draw and away each include a lowered pose and a return. The sheet uses the 65° vertical, 16:9 camera and a blurred background painted for presentation.

## Remaining compromises

I would refine the wrist bend and finger contact during the charging stroke. Some wear repeats on mirrored panels. The player-facing receiver has about 26 pixels per centimetre, but smaller trims, parts of the lower body and sections of the sleeves fall below 25. The reference directory was empty, so scale comes from the grip and arm fit.

## Rebuild

Run `node blender.mjs make.py` from the project directory. The Blender script calls `paint.py`, `sheet.py` and `report.py` through the local Python 3 with NumPy and Pillow. Run `python3 verify.py` to check the GLBs. The Blender build also accepts `-- audit fast` for the rest-mesh check and `-- roundtrip` for an import check.
