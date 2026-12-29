# Canyon Station · Scoped police rifle

| File | Triangles | Closed shells | Mesh objects |
| --- | ---: | ---: | ---: |
| vm-rifle-scoped.glb | 30,408 | 45 | 20 |
| w-rifle-scoped.glb | 6,480 | 41 | 1 |

Both files embed the same three 4096 × 4096 JPEGs at quality 95 with 4:4:4 sampling. Base color uses sRGB. The normal map uses tangent space and +Y. The linear packed map stores occlusion in red, roughness in green and metallic in blue. The bake used a 112,172-triangle source, with 18 pixels between chart bounds. The player-facing housing, fore-end, bridge and optic use about 61–66 pixels per cm. Small fittings and return surfaces use less.

Length is 759 mm. The world pivot is at the grip. Both models face Blender −Y before conversion to glTF +Y up. Shells are counted after merging UV and normal splits by position within each object. The stock, grip and guard form one continuous shell.

## Motion

The view file retains the supplied 49-bone bind pose and contains only the weapon meshes and rig. The police arms appear in the sheet for inspection. Each weapon vertex uses one joint. Times are in seconds from frame zero at 30 fps.

| Action | Length | Loop | Magazine clear | Magazine seated | Ready / end |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.000 | Yes | — | — | Continuous |
| run | 0.600 | Yes | — | — | 0.600 |
| draw | 0.700 | No | — | — | 0.700 |
| away | 0.400 | No | — | — | Stowed |
| fire | 0.433 | No | — | — | 0.433 |
| aim-in | 0.200 | No | — | — | 0.200 |
| aim-idle | 2.000 | Yes | — | — | Continuous |
| aim-fire | 0.533 | No | — | — | 0.533 |
| reload | 2.400 | No | 0.567 | 1.600 | 2.400 |
| reload-empty | 3.033 | No | 0.567 | 1.600 | 3.033 |
| look | 3.000 | No | — | — | 3.000 |

The magazine clears at frame 17. The hand takes it below the frame for the exchange, returning the same mesh on the mag joint. It seats at frame 48. The extra charging stroke runs from frame 63 through 73 on reload-empty. The muzzle and port anchors follow their new positions in the actions.

At 65° vertical and 16:9, a 320 × 180 silhouette check of every authored frame, including the arms, measured 13% coverage at idle and 26.5% maximum during look. Only aimed actions enter the central six-pixel square.

## Limitations

The separate lens has a painted coating and reticle. Live magnification requires the game's scope shader. The glove compresses slightly into the magazine, and some closed fittings have hidden contact faces. The world model loses some of the pressed magazine depth and dial knurling at close range.
