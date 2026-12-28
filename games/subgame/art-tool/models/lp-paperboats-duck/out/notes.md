# Paperboats · Pond duck

1,698 triangles in 2 shells. The duck is one closed surface (1,634 triangles). The separate water ripple uses 64. One embedded 1024 × 1024 JPEG supplies both unlit materials. The closest UV islands are 10.6 pixels apart.

## GLB comparison

I read `refs/duck.glb` and `lp-paperboats-duck.glb` back. The following names match in both files.

- Bones — `low`, `body`, `head`, `tail`, `wingL`, `wingR`
- Meshes — `ring-light`, `soft`
- Materials — `lit_shine`, `wax`

| Action | Reference span | Export span | First to last sample in both | Samples per channel |
|---|---:|---:|---:|---:|
| `flap` | 1.500000 s | 1.500000 s | 0.041667–1.541667 s | 19 |
| `swim` | 2.083333 s | 2.083333 s | 0.041667–2.125000 s | 26 |

The rest transforms, joint hierarchy, inverse bind matrices, key times and sampled values match exactly. Both ducks measure 1.874023 m from belly to crest, including the part below the pond surface.

The new skin uses at most two influences per vertex. I checked 89 poses after reimport, including rest and both clips at 24 fps. No intersections or gaps under 4 mm between nonadjacent triangles appeared.

## Art note

The crest tip still looks angular in close profile. I kept the extra loops around the eyes and wing folds for a steadier expression and cleaner flaps.
