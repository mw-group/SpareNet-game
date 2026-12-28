# Paperboats · Garden Pond

The build reads back each GLB and compares its names, bounds and origin with the corresponding reference. Coordinates below are GLB X, Y, Z in metres, with Y up. Both corners match exactly before rounding. In both sets every object and mesh is named `hard`, uses `solid`, and has an identity transform with origin (0, 0, 0). The bow points down Blender −Y, or GLB −Z.

| File | Triangles | Shells | Minimum | Maximum | Names, bounds and origin |
| --- | ---: | ---: | --- | --- | --- |
| boat0-0.glb | 2382 | 1 | -0.535645, -0.010742, -1.398926 | 0.535645, 1.890137, 1.398926 | exact |
| boat0-1.glb | 2382 | 1 | -0.535645, -0.011719, -1.398926 | 0.535645, 1.799805, 1.398926 | exact |
| boat0-2.glb | 2382 | 1 | -0.535156, -0.012207, -1.398926 | 0.535156, 1.709961, 1.398926 | exact |
| boat1-0.glb | 2382 | 1 | -0.535645, -0.010742, -1.398926 | 0.535645, 1.890137, 1.398926 | exact |
| boat1-1.glb | 2382 | 1 | -0.535645, -0.011719, -1.398926 | 0.535645, 1.799805, 1.398926 | exact |
| boat1-2.glb | 2382 | 1 | -0.535156, -0.012207, -1.398926 | 0.535156, 1.709961, 1.398926 | exact |

One closed shell per boat after joining coincident UV and normal splits. Shortest mesh edge 10.45 mm. No disjoint triangle pair comes within 5 mm. Each file has normals, one UV set, no vertex colours and one unlit base colour. All six embedded 1024 × 1024 JPEGs are byte-identical. Mirrored folds reuse the same print. The smallest gap between distinct atlas regions is 11.00 pixels.

JPEG SHA-256 `de480786dfca0dfdd2ebbd427f27b597fcd4b861022720a349fd40a64d76bcdf`

**Art note** — The small water beads repeat across mirrored folds. From far away the sag, dark tide line and torn silhouette carry the damage.

Rebuild from the project root with `node blender.mjs make.py`. The contact sheet uses emission renders of the reimported GLBs.
