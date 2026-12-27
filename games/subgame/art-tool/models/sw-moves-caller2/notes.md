# The Caller

Only `idle` (4.00 s) and `turn` (1.20 s). Both use 30 fps and linear keys on all 24 bones. The accepted meshes, skin weights, UVs, normals, bind matrices and embedded JPEG match the source byte for byte. The node hierarchy, rest transforms and material are unchanged.

**2,194 triangles** · 2,084 body + 110 stool · one 512 × 512 JPEG · three closed shells after welding coincident export splits (body, stool, shim).

## Playback checks

Measured the decoded GLB, including both endpoints. Angles below are flexion from straight. The elbows and knees kept their original bend direction.

| Clip | Samples | Worst sole slip | Lowest point | Knees | Elbows | Triangle crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| idle | 121 | 0.00 mm | 0.00 mm | 92.8–92.8° | 62.6–98.4° | 0 |
| turn | 37 + 2 leg keys | 8.88 mm | -6.49 mm | 92.3–101.9° | 72.6–103.4° | 0 |

- **Idle.** Shoulder rises (L/R) measured 25.3/24.8 mm at the first breath around frame 24 and 24.7/25.2 mm around frame 83. The top of the neck moved -79.7 mm at frame 33 and +120.0 mm at frame 76. The left hand leaves and returns between frames 66 and 90. Hand-to-bell clearance was 0.5–1.0 mm over frames 76–80.
- **Turn.** Left sole +60.0 mm at frame 9, then right +60.0 mm at 27. Measured all 11 contact vertices per shoe with game yaw added at ±60°/s, in both playback directions across the seam. Left plant 18–37 and right −1–18 on the repeating 36-frame cycle. Maximum drift was 8.88 mm left and 8.88 mm right. The extra leg keys at 0.25 and 35.75 frames preserve the incoming idle speed.
- **Seat.** The stool has only root weights. Its existing parent `sw-caller` rolls 2° at frames 8 and 26 without yaw or translation. Play that channel with the bones. The `root` bone stays at zero with its original local rotation and scale. The lowest point was the stool shim. Body minimum was -0.95 mm. Bell pitch peaked at frames 12 and 29.
- **Loops.** Both endpoint poses equal the accepted idle start exactly. Maximum incoming/outgoing local speed difference was below 0.001 mm/s, 0.0001°/s and 0.00001 scale units/s. No blows, HIT frames, strike speed peaks or held warnings.
- **Geometry.** No nonadjacent triangle intersections, including limb against trunk, in any frame. Blender also checked quarter frames. Evaluated modifier positions agreed with the exported skin within 0.0021 mm per axis. Reviewed front, profile and elevated player views over four passes.

## Compromise

The turn has to pass through the forward-facing idle pose. The neck and horn lead by 25° and the chest by 10° through frames 8–28, easing in and out near the join. The return to centre is most visible on repeated turns.

Rebuild with `node blender.mjs make.py`, then `python3 -B finish.py`. For the three review angles use `python3 -B review.py final`.
