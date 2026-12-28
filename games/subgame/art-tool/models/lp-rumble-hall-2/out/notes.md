# hall2

**29,588 / 29,790 triangles** · 199 loose shells · two embedded base-color JPEGs

| Object | Mesh | Material | Triangles | Shells | Texture |
|---|---|---|---:|---:|---:|
| `hard` | `hard` | `solid` | 18,998 | 23 | 2048 × 2048 |
| `hard-light` | `hard.001` | `lit_shine` | 10,590 | 176 | 1024 × 512 |

Shell counts use connected vertices after welding exact position matches within each mesh. The bulbs, glass ornaments and rail sections account for most of them. Both meshes have normals and UVs. The two atlases use a 14 px gutter between painted regions.

## Program comparison with refs/hall2.glb

Both files use the object, mesh and material names above with identical assignments, identity transforms and origins at (0, 0, 0). Both have the same +Y-up bounds in metres, from (-5.250, -0.331, -9.055) to (5.250, 3.000, 24.000). Size is (10.500, 3.331, 33.055), with 0% change on each axis. The approach faces the pit along +Z in glTF.

All 608 surface samples matched within 0.01 mm across the approach, foul line, walkways, rails, opening, pit walls, cushion, backstop and tray. The center lane is open as in the source. The warm color seen through it on the sheet comes from the preview background.

## Finish

The tiny bulbs still look faceted close up. The lacquer reflections are painted and stay fixed as the camera moves.

Rebuild with `node blender.mjs make.py`. Add `-- checks` for extra inspection angles and geometry diagnostics.
