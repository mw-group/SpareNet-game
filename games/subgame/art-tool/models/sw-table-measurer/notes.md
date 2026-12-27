# The Measurer · table

One 6.00 s loop at 30 fps. Frames 0–180 inclusive, LINEAR keys on all 32 bones. The seated pose is held through a single breath. The nose descends 36.9 mm to its low point at frame 111, then lifts. Chest travel in height is 4.2 mm.

## Export

- 3,687 triangles. One embedded 1024 × 1024 JPEG, one unlit material.
- 10 connected shells after welding UV cuts within each mesh. Body 5 including the four paper packets, coil 4, line 1. The main figure is one continuous surface.
- Original nodes, skin, bind matrices, geometry, weights, UVs and texture verified unchanged against sw-measurer.glb. Only the animation data was replaced. The hip control uses uniform compression for the gathered hem, compensated on the child chains.
- Box guides appear only in the pictures. The 900 × 500 mm tabletop is 360 mm high, centred 620 mm forward. The bowl proxy is centred 550 mm forward.

## GLB readback · all 181 frames

- Zero root travel. No game step. Maximum displacement of skinned shin, foot and toe vertices from frame 0 was 0.000000 mm left and 0.000000 mm right. Lowest vertex -0.723 mm relative to the floor.
- Loop seam across all skinned vertices, position error 0.000000 mm and velocity difference 0.000000 mm/s. Peak second difference 0.113 mm/frame².
- Flexion from straight, L elbow 111.5–113.9°, L knee 130.4–130.4°, R elbow 112.0–114.2°, R knee 145.5–145.5°. The hinge direction stays positive throughout, minimum signed alignment 0.526.
- 0 non-adjacent triangle intersections, including limbs against trunk. Excludes shared vertices and the line join. All triangles clear the table and bowl.
- Maximum hand and finger control drift 0.00012 mm. Maximum hand-to-tape gap 0.20 mm left and 0.18 mm right. Lap tape drift 0.00014 mm. Section lengths 87.5–108.4% of the accepted opening pose. End-ring mismatch 0.000000 mm.
- No attack, warning or hit window. Strike speed does not apply. The black strip shows the profile of the idle loop.
- Blender reimport, one action named `table` from 0 to 180. At nine playback samples, mesh bounds matched the GLB calculations within 0.00034 mm.

## Review

I would have liked a tighter roll. The large coil rides with the coat and the last 30 cm of line stays on the floor because of the accepted weights. The working length makes one loose roll under her hands.
