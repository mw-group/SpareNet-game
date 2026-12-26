# Field arms

| File | Triangles | Embedded image | Connected shells |
| --- | ---: | --- | --- |
| sw-pendulum.glb | 590 | 512 × 512 JPEG | 1 |
| sw-coatstand.glb | 696 | 512 × 512 JPEG | 1 |
| sw-umbrella.glb | 646 | 512 × 512 JPEG | `closed` 1, `open` 1 |
| sw-casement.glb | 432 | 512 × 512 PNG | `frame` 1, `glass` 2, `shards` 6 |
| sw-pillow.glb | 154 | 512 × 512 JPEG | 1 |

Counts include all states. Shells share at least one vertex after welding UV splits. The feather meets the seam at one point. The umbrella stretchers meet the shaft and canopy at their ends.

## In game

- Each GLB has its own unlit base colour image. Only the glass uses a binary alpha mask.
- The umbrella defaults to `closed` (328 triangles). Select the `open` scene (318) for guard.
- The casement defaults to `intact`, with `frame` (418) and `glass` (4). The `broken` scene reuses the frame and substitutes `shards` (10). The two pane surfaces share one glass mesh.
- The scale strips use the reference sword and 105 pixels per metre. The hero uses the first frame of each named clip. For `toss` I placed a pillow corner in the fist. Its file origin stays centred.

## What still bothers me

The tight hook curls show facets in close-up. The feather nearly disappears from above. The mist on the glass loses contrast against pale paper.
