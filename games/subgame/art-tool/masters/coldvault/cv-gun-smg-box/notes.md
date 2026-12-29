# Canyon Station / Box machine pistol

| File | Triangles | Closed shells | Texture set |
| --- | ---: | ---: | --- |
| vm-smg-box.glb | 21,192 | 43 | 4096 × 4096 |
| w-smg-box.glb | 6,948 | 43 | 4096 × 4096 |

Both files embed the same three quality-95 JPEGs. Base Color is sRGB. Normal uses tangent-space +Y. ORM stores occlusion in red, roughness in green and metalness in blue. The packed islands have an 18 px gutter. The exposed receiver sides use about 73 px/cm.

The grip is the world origin. No earlier SMG was supplied for a size comparison. The body, stick magazine and extended stock give the model a length of 47.5 cm and a height of 28.7 cm. The view model uses the exact 49-joint rest skeleton and inverse binds from the police arms. The arms appear only in the preview.

## Animation

Times are seconds from frame zero at 30 fps. Magazine out means the old magazine has cleared the grip. Magazine in means the new one has seated. Ready marks the return to the firing pose. An em dash means the event does not apply.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.00 | Yes | — | — | 0.00 |
| run | 0.60 | Yes | — | — | — |
| draw | 0.70 | No | — | — | 0.70 |
| away | 0.40 | No | — | — | — |
| fire | 0.40 | No | — | — | 0.40 |
| aim-in | 0.20 | No | — | — | 0.20 |
| aim-idle | 2.00 | Yes | — | — | 0.00 |
| aim-fire | 0.47 | No | — | — | 0.47 |
| reload | 2.40 | No | 0.67 | 1.63 | 2.40 |
| reload-empty | 3.00 | No | 0.67 | 1.63 | 3.00 |
| look | 3.00 | No | — | — | 3.00 |

The magazine leaves the picture before the replacement comes up. Both use the same mesh and mag joint. In reload-empty the charging handle comes back on frames 63–69 and returns by frame 73.

## Remaining limitations

The sling swings from a single keyed joint. Its lower loop holds its shape during fast moves. The tape has folds and weave, but the cut fibres at its edges are painted. The glove can overlap the charging handle slightly in close-up. Closed fittings retain contact faces at their joints.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The build uses Blender for the three geometry passes and renders, a local C++ baker and the installed Python 3 with NumPy and Pillow. Source paintings and prompts are in `art/`.
