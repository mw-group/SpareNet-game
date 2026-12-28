# room1 · Winter Bathhouse

**13,070 / 13,100 triangles** · **23 loose shells** after joining coincident positions within each object · **one shared 2048 × 2048 JPEG** at quality 97. Both materials sample the same embedded base colour atlas. Each painted region has 8 px of edge bleed.

## File comparison

Read both GLBs back and compared the indexed meshes. The object, mesh and material names and pairings below match `refs/room1.glb`. Both files use identity transforms at (0, 0, 0), in metres, with +Y up and +Z forward in glTF. The two boxes match within 0.00001 m. Coordinates are in glTF order.

| Object | Mesh | Material | Triangles | Shells | Bounds in both files, m |
| --- | --- | --- | ---: | ---: | --- |
| `hard` | `hard` | `solid` | 13,038 | 7 | (-5.8, -0.1, -8.4) to (5.8, 2.988, 8.4) |
| `hard-light` | `hard.001` | `lit_shine` | 32 | 16 | (-3.175, 0.765, -3.525) to (3.175, 1.035, 3.525) |

Overall size is 11.6 × 3.088 × 16.8 m. All cedar deck vertices are at Y = 0. The reference keeps the central play area empty, so the movable table and players are outside this asset. The 16 lamp panes are separate on `hard-light`.

The export has normals and UVs, identity nodes, no vertex colours, cameras, lights, morphs or Draco. The unlit renders use the exported colour texture.

## Art review

The edges of the pine boughs still look angular in close-up. The pool ripples and lantern light are painted in and stay fixed.
