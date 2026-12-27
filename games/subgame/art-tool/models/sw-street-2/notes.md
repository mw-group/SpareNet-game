# Morning Scale Street

All 24 models embed the original 1024 × 1024 `refs/lane.jpg` (429,589 bytes). One unlit material `set`, mesh `hard`. Counts treat surfaces sharing an edge as connected, even across UV seams.

| Model | Near tris | Far tris | Near shells | Far shells | Lowest overlap |
|---|---:|---:|---:|---:|---:|
| sw-sheet | 40 | 8 | 3 | 1 | 66% |
| sw-sheet-short | 32 | 8 | 3 | 1 | 71% |
| sw-sheet-small | 60 | 12 | 4 | 1 | 84% |
| sw-bell | 220 | 36 | 1 | 2 | 89% |
| sw-horn | 140 | 28 | 1 | 1 | 86% |
| sw-board | 60 | 14 | 1 | 2 | 77% |
| sw-landgate | 118 | 14 | 1 | 1 | 90% |
| sw-chute | 38 | 6 | 1 | 1 | 14% |
| sw-hand | 406 | 24 | 1 | 1 | 88% |
| sw-lasts | 200 | 28 | 9 | 1 | 66% |
| sw-grindstone | 128 | 24 | 4 | 2 | 85% |
| sw-housescale | 288 | 48 | 1 | 7 | 68% |

Overlap is the lowest silhouette intersection over union in five orthographic samples (front, side, two obliques, overhead). The test uses the same bounds for each pair.

## Remaining compromises

- The switch at 45 m is visible on some props. The scale keeps two diagonal stays at distance. The shelf loses the pairs, the washing line closes the gaps and the gate loses its crossbar. The thin sheets differ most from above.
- The six-triangle far chute uses a two-sided skin. Like sections tile, but its end profile differs from the thick near chute. Several far models use separate closed pieces.
- The long linen and broad metal surfaces stretch their trim patches below the density target. The fixed atlas limits padding. The distant horn, board and chute read lighter in the surface samples. Fingers, cloth edges and contact points are finer than the general geometry limits.

Rebuild with `node blender.mjs make.py stage catalog` then `python3 -B proof.py`. The three scenes and both catalogues use the exported GLB triangles, UVs and embedded image.
