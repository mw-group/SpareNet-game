# Canyon Station · Police SMG

| Model | Triangles | Mesh objects | Closed shells |
|---|---:|---:|---:|
| `vm-smg-police` | 28,628 | 10 | 10 |
| `w-smg-police` | 6,992 | 1 | 10 |

Both GLBs embed the same three 4096 × 4096 JPEGs at quality 95. One UV layout serves base colour, +Y tangent normals and packed occlusion, roughness and metallic (RGB). The view receiver averages 83 px/cm and the rear sight 120 px/cm. The atlas has 22 px gutters.

The 626 mm length, grip origin, view bind pose, part names and 11 clips follow the earlier SMG. The shared arms appear only in the sheet. The 130,804-triangle source supplies the curvature, ambient occlusion and smooth normal bake. Fasteners, the charging guide, the open muzzle vents and the magazine pressings are formed in the mesh. Fine grooves, drive slots, chipped finish and the fabric weave use texture relief.

## Actions

At 30 fps, frame 0 is the first sample. Times below are in seconds. Ready marks the return to the idle or aimed hold. Both reloads exchange the magazine below the frame. The empty change pulls the handle back at frames 63–68 and releases it by frame 74.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
|---|---:|:---:|---:|---:|---:|
| `idle` | 3.00 | Yes | — | — | 0.00 |
| `run` | 0.60 | Yes | — | — | — |
| `draw` | 0.70 | No | — | — | 0.70 |
| `away` | 0.40 | No | — | — | — |
| `fire` | 0.43 | No | — | — | 0.43 |
| `aim-in` | 0.20 | No | — | — | 0.20 |
| `aim-idle` | 2.00 | Yes | — | — | 0.00 |
| `aim-fire` | 0.43 | No | — | — | 0.43 |
| `reload` | 2.40 | No | 0.60 · F18 | 1.53 · F46 | 2.40 |
| `reload-empty` | 3.03 | No | 0.60 · F18 | 1.53 · F46 | 3.03 |
| `look` | 3.00 | No | — | — | 3.00 |

## Limitations

The right middle fingertip presses about 3 mm into the grip at idle. The cloth has sculpted folds, but the frayed edges are painted. The stock stays open in all clips.

Rebuild and check from the project folder with `node blender.mjs make.py -- verify`. Keep the painted sources in `art/` and the reference GLBs in `refs/`. The verification pass also compares the original keys in `out-low/`.
