# Southern hydraulic works

217,182 triangles across four room meshes. One connected surface per room after welding attribute seams, zero detached shells. Ten repeating 2048 × 2048 material sets, each with colour, tangent-space +Y normal and packed occlusion / roughness / metallic. All 30 images are embedded JPEGs at quality 95. Linear COLOR_0 carries Cycles lighting and contact shade, graded to 0.22–1.0.

| Room | Triangles |
| --- | ---: |
| room-canal | 43,770 |
| room-dock | 49,379 |
| room-tunnel | 28,339 |
| room-turbine | 95,694 |

Ten eye views and two overhead cutaways show colour × vertex light. Neighbour walls belong to adjoining sectors. Dense tiled height fields supply surface normal, occlusion and curvature. Curvature modulates the wear.

The exported mesh passed 160,000 rays from 200 walkable eye positions against the plan with neighbour boundaries in place. No unintended escapes. All 50 southern architectural solids and three ramps were sampled. Maximum sampled surface offset was 2.80 cm. All seven cover anchors match their blockout centres in the 55-entry placement list.

**Limitations** — The cliff crest follows the straight collision line. The rear dock windows open into the control room. The high clerestories and security grilles retain opaque backing. Fine floor wear can repeat on long views. Loose assets were checked by anchor only.
