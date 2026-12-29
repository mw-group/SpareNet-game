# Canyon Station · Bandit rifle

| File | Triangles | Closed shells | Mesh objects | Rig |
| --- | ---: | ---: | ---: | --- |
| vm-rifle-bandit.glb | 28,848 | 16 | 16 | 49 shared joints |
| w-rifle-bandit.glb | 6,224 | 16 | 1 | None |

Each GLB embeds the same three **4096 × 4096** quality 95 JPEGs. Base colour includes contact shade. Normal uses tangent space with +Y up. The third image packs occlusion, roughness and metallic into R, G and B. UV charts have 20 pixels of separation and unique surfaces on each side.

Both versions use a continuous shell from the butt through the receiver and vented fore-end. The grip is the world origin, with the muzzle toward Blender −Y. The rifle is 790 mm long. The view model retains the earlier Bandit takes and police rig. The police arms appear only in the proofs.

## Animation

Times are seconds with frame numbers in parentheses, counted from frame 0 at 30 fps. Out marks separation, in marks seating and ready marks the end of recovery. The loops repeat from their first frame.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
| --- | ---: | :---: | --- | --- | --- |
| idle | 3.000 (90) | Yes | — | — | 0.000 (0) |
| run | 0.600 (18) | Yes | — | — | — |
| draw | 0.700 (21) | No | — | — | 0.700 (21) |
| away | 0.400 (12) | No | — | — | — |
| fire | 0.433 (13) | No | — | — | 0.433 (13) |
| aim-in | 0.200 (6) | No | — | — | 0.200 (6) |
| aim-idle | 2.000 (60) | Yes | — | — | 0.000 (0) |
| aim-fire | 0.533 (16) | No | — | — | 0.533 (16) |
| reload | 2.400 (72) | No | 0.467 (14) | 1.567 (47) | 2.400 (72) |
| reload-empty | 3.033 (91) | No | 0.467 (14) | 1.567 (47) | 3.033 (91) |
| look | 3.000 (90) | No | — | — | 3.000 (90) |

## Finish notes

The world model loses some rounding on the small controls. The cloth sits tight against the stock, with loose fibres in the maps. The feed detail is baked, and the existing reload reuses the magazine below frame.

Rebuild with `node blender.mjs make.py` in the project folder. Add `-- check qa` for extra proofs and contact tests.
