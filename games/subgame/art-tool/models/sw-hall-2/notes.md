# Weighing Gate

| Asset | Triangles | Shells | JPEG bytes |
|---|---:|---:|---:|
| sw-net.glb | 186 | 17 | 542,187 |
| sw-net-far.glb | 60 | 12 | 542,187 |
| sw-stack.glb | 240 | 2 | 542,187 |
| sw-stack-far.glb | 40 | 1 | 542,187 |
| sw-weights.glb | 416 | 20 | 542,187 |
| sw-weights-far.glb | 90 | 8 | 542,187 |

Shells count connected components before splitting normals and UVs. The grounded pieces extend to −0.30 m and stay open below. The walking surface runs from 2.55 m to 2.60 m.

All six image buffer views were read back and compared byte for byte with the original 1024 × 1024 `refs/things.jpg`. The source and each embedded JPEG share SHA-256 `e1704ec0c19061ffbc10a97c3843cb6d29a8f61f3ae2f11d8dc79d9d2c6094b5`.

The far net merges the sacks and crate into one bundle. The far weights fill in the handle openings. The horizontal silhouette checks pass, but a few steep or tilted views drop below 85% overlap. Some large far lead faces go down to about 76 pixels/m to keep the worn rim continuous. Trim reuse means UVs overlap deliberately.
