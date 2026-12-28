# After closing

| Asset | Triangles / limit | Loose shells |
| --- | ---: | ---: |
| yard.glb | 52,238 / 60,560 | 288 |
| ball.glb | 3,072 / 6,660 | 1 |

One shared 2048 × 2048 base-color JPEG, embedded byte-for-byte in both files under the room allowance. Painted swatches repeat, with 10 px between separate atlas regions. Shell counts weld UV and normal splits at coincident positions.

## Export checks

Compared both GLBs with their files in `refs/`. All object, mesh and material names match. Both use identity transforms and the same (0, 0, 0) origin as the originals, at pitch level for the yard and at the center of the ball. Bounds below match both versions within 0.01 mm, in glTF X, Y, Z metres with Y up.

| Object | Mesh | Material | Triangles | Shells | Bounds |
| --- | --- | --- | ---: | ---: | --- |
| stones | stones | floor_shine | 2 | 1 | (-15, 0, -10) to (15, 0, 10) |
| far | far | far_shine | 35,542 | 188 | (-16, 0, -10) to (16, 7.2, 10) |
| ring | ring | ring_shine | 16,694 | 99 | (-13.25136, 0, -7.0075) to (13.24812, 5.2, 6.4375) |
| ball | Icosphere | ball_shine | 3,072 | 1 | (-0.16, -0.16, -0.16) to (0.16, 0.16, 0.16) |

The floor corners match exactly. The four goalpost centers and both crossbar heights match within 1 mm. No overlapping near-parallel faces found in the 5 mm test. Normals and UVs are present, with no vertex colors, morphs, cameras, lights or Draco.

## Art notes

The sunset repeats in pairs of windows. The painted fish have less depth than the fruit at low viewing angles. The ball’s baked highlights turn with it.

Rebuild with `node blender.mjs make.py`. The sheet uses unlit renders of the reimported GLBs.
