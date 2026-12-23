# The Drowned Coast

All twelve files embed the same 1024 × 1024 JPEG. Each uses one opaque material `set` and one mesh `hard`. Shells count connected components after welding matching positions across UV seams.

| Model | Triangles | Limit | Shells |
|---|---:|---:|---:|
| m3-house-a | 2393 | 2400 | 34 |
| m3-house-a-far | 150 | 150 | 1 |
| m3-house-b | 2400 | 2500 | 29 |
| m3-house-b-far | 150 | 150 | 1 |
| m3-seamark | 2668 | 2700 | 8 |
| m3-seamark-far | 168 | 170 | 1 |
| m3-bell | 360 | 380 | 2 |
| m3-gate | 972 | 1000 | 1 |
| m3-gate-far | 68 | 70 | 1 |
| m3-room | 616 | 620 | 6 |
| m3-shutter | 286 | 300 | 1 |
| m3-wheel | 368 | 380 | 2 |

## Checks

The near models reach 70 px/m by UV area per triangle. The far models use small projections in the lower right of the same sheet. Each is a single closed shell. The tower leans 6° with the tide band and ledges in its local frame.

## Remaining compromises

The far cottages keep all six stilts and the diagonal braces. Their ladder and rails drop out at the switch. The tower’s upper stone courses repeat more than I’d like. I compared the transition in unlit Blender views. Its visibility in the game depends on the camera and display.

Rebuild with `node blender.mjs make.py` in the parent directory. The retained source paintings are `materials.png`, `carvings.png`, and `tide.png`.
