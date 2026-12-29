# Heavy pistol

| File | Triangles | Closed shells | Mesh objects |
| --- | ---: | ---: | ---: |
| vm-pistol-heavy.glb | 19,290 | 18 | 18 |
| w-pistol-heavy.glb | 6,632 | 18 | 1 |

The two files embed byte-identical 4096 × 4096 JPEGs at quality 95. The set includes sRGB base colour, a +Y tangent normal map and linear occlusion, roughness and metallic in R, G and B. The reference arms only appear on the sheet. The view model uses their 49 joints and inverse bind matrices, with one joint per weapon vertex.

The pistol measures about 262 × 160 × 41 mm. No previous pistol was supplied for a size comparison. The world origin is inside the grip.

## Actions

30 frames per second. Times are seconds from clip start. Out marks full clearance of the well, in marks seating and ready marks the return to firing control. The seven-round magazine passes below frame for the swap.

| Name | Length | Loop | Out | In | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.00 | yes | — | — | — |
| run | 0.60 | yes | — | — | — |
| draw | 0.70 | no | — | — | 0.700 |
| away | 0.40 | no | — | — | — |
| fire | 0.60 | no | — | — | 0.600 |
| aim-in | 0.20 | no | — | — | 0.200 |
| aim-idle | 2.00 | yes | — | — | — |
| aim-fire | 0.70 | no | — | — | 0.700 |
| reload | 2.40 | no | 0.733 | 1.667 | 2.200 |
| reload-empty | 2.90 | no | 0.767 | 1.767 | 2.600 |
| look | 3.00 | no | — | — | 3.000 |

The empty reload locks the slide back and releases it at 2.00 s. The muzzle and port joints are keyed to the pistol. The shot and ejection effects are left to the game.

## Remaining compromises

The shared gloves compress into one another around the thumbs. The magazine exchange reuses one mesh below frame. The smallest fasteners and grip diamonds rely on the maps and lose relief at grazing angles.

## Rebuild

From the project directory run `node blender.mjs make.py`. The source paintings and concept are kept next to the script. The model build uses Blender 5.1, the installed system Python with NumPy and Pillow, and clang++ for the ray bake.
