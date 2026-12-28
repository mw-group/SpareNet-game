# Bathhouse table tennis

I compared the exported GLBs with their matching files in `refs/`. Each keeps its original object, mesh, material and origin. All nodes have identity transforms. Shell counts join identical positions across UV and normal splits. Each mesh is closed and consistently wound.

| File | Triangles / limit | Loose shells | Object / mesh / material | Origin (m) |
| --- | --- | --- | --- | --- |
| table | 1220 / 1240 | 1 | hard / hard / solid | (0, 0, 0) |
| bat0 | 708 / 720 | 1 | hard / hard / solid | (0, 0, 0) |
| bat1 | 708 / 720 | 1 | hard / hard / solid | (0, 0, 0) |

## Bounds

These are glTF XYZ coordinates in metres, with Y up. The last column gives the largest size change along any axis. The bat pivots remain in the grips. Red and blue face Blender −Y, with charcoal on the back. The table keeps the open span between the posts.

| File | Reference min to max | Export min to max | Change |
| --- | --- | --- | --- |
| table | (-0.8375, 0, -1.395) to (0.8375, 0.915, 1.395) | (-0.8375, 0, -1.395) to (0.8375, 0.915, 1.395) | 0.00000% |
| bat0 | (-0.081739, -0.068, -0.01325) to (0.081739, 0.2022, 0.01325) | (-0.081739, -0.068, -0.01325) to (0.081739, 0.2022, 0.01325) | 0.00000% |
| bat1 | (-0.081739, -0.068, -0.01325) to (0.081739, 0.2022, 0.01325) | (-0.081739, -0.068, -0.01325) to (0.081739, 0.2022, 0.01325) | 0.00000% |

## Shared paint

Each file embeds the same 1024 × 1024 JPEG as its only base colour texture. The measured gap between distinct UV charts is at least 11 pixels. Matching parts reuse the same charts. Both bats have identical geometry. Only the front rubber samples a different swatch.

SHA-256 `237c0536a57173376a2bd8986c61100ef626d6070d21b90d328996424391be8d`

## Remaining compromise

The arch undersides have less grain definition than the outer rails. In a close edge view the brass post caps still show their facets.
