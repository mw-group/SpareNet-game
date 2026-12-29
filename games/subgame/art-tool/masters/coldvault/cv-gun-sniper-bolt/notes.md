# Canyon Station • Bolt rifle

| File | Triangles | Mesh objects | Loose shells |
|---|---:|---:|---:|
| vm-sniper-bolt.glb | 33,344 | 19 | 19 |
| w-sniper-bolt.glb | 6,612 | 1 | 14 |

Shells are connected components after joining coincident vertices inside each mesh. The unrigged world mesh measures 1.233 m along Blender −Y from butt to muzzle. Its origin is at the grip.

Both files embed the same three 4096 × 4096 JPEGs at quality 95 with full chroma resolution. Burnish uses sRGB base colour, tangent-space +Y normals and linear occlusion, roughness and metallic in R, G and B. The 221,084-triangle master supplies surface normals, curvature and ray-traced occlusion. The near stock flats, receiver exterior, eyepiece, bolt and dials have dedicated UVs. The rear lens averages 136 px/cm.

The view model uses the 49-joint police bind pose and contains no arm geometry. The shared arms appear on the sheet. The separate `lens` carries a painted reflection and reticle. A live magnified view requires the game's scope pass on this surface.

## Playback

Times are seconds. Frames start at zero at 30 fps. Magazine out marks first clearance and magazine in marks full seating. Ready marks the end of recovery.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
|---|---:|:---:|---:|---:|---:|
| idle | 3.000 | yes | — | — | — |
| run | 0.600 | yes | — | — | — |
| draw | 0.700 | no | — | — | 0.700 (F21) |
| away | 0.400 | no | — | — | — |
| fire | 0.500 | no | — | — | — |
| bolt | 1.100 | no | — | — | 1.100 (F33) |
| aim-in | 0.200 | no | — | — | 0.200 (F6) |
| aim-idle | 2.000 | yes | — | — | — |
| aim-fire | 0.600 | no | — | — | — |
| reload | 2.400 | no | 0.533 (F16) | 1.667 (F50) | 2.400 (F72) |
| reload-empty | 3.367 | no | 0.533 (F16) | 1.667 (F50) | 3.367 (F101) |
| look | 3.000 | no | — | — | 3.000 (F90) |

Play `bolt` after `fire`. The handle lifts at F7, brass clears the port at F14, the slide reaches its rear stop at F17 and locks at F25. The right hand returns by F33. The case is animated on `part1`. The empty reload cycles the action from F69 to F87. The magazine swaps below the frame. `aim-fire` returns to `aim-idle` so the game can blend out before cycling.

## Finish review

I kept the original motion keys. The muzzle briefly crosses the centre on frames 2–3 of hip fire, and the right glove creases at full bolt travel. Some bevels, the butt and the distant barrel fall below 60 px/cm. The small adjustment screws outside the scope mounts use baked relief.

Rebuild from this folder with `node blender.mjs make.py`. Add `-- verify audit` to reimport the exports and check the camera at every frame.
