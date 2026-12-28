# Snowball

4,496 triangles · 1,024 × 1,024 JPEG at quality 97 · 3 connected shells

The snowman and flying hat use 2 shells together. The sledge is one welded shell. Rest height matches the reference at 2.01037 m. Both materials share the baked colour atlas with 10 px between charts.

Checked the rest pose, all 91 frames and 88 intervening half-frames. No intersections or same-facing clearances under 4 mm were found. The skin uses at most three weights per vertex.

## GLB comparison

Read back from `refs/rider.glb` and `out/lh-snowball.glb`. The two files match on all nine joint names, the rest transforms, inverse bind matrices, mesh names, material names and animation channels. Every stored time, value and interpolation mode matches.

- Bones in both files — sled, head, hat, tail1, tail2, armL, foreL, armR, foreR
- Meshes in both files — man, sledge
- Materials in mesh order — wax, solid

| Action in both | First–last frame at 24 fps | Reference span | Export span |
| --- | --- | --- | --- |
| cheer | 1–21 | 0.833333 s | 0.833333 s |
| ride | 1–43 | 1.750000 s | 1.750000 s |
| shock | 1–27 | 1.083333 s | 1.083333 s |

All three clips start at frame 1. Their final timestamps are 0.875000, 1.791667 and 1.125000 seconds respectively.

## Art review

The runner curls still look a little angular up close. I blended the mittens toward the head bone so they clear the brim during `cheer`. That shortens their swing.

Rebuild from the project folder with `node blender.mjs make.py`.
