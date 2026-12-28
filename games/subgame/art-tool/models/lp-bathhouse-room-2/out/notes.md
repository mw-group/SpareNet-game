# room2 · Bathhouse Hall

26,132 of 26,330 triangles. Five embedded 2048 × 2048 JPEG colour maps with 8 px of bleed per chart edge. The five opaque slots share the name `solid`. The four globes use `lit_shine` and share the fittings image.

## GLB comparison

The script read both GLBs. Node, mesh and material names match by part. Both nodes retain the identity transform and origin (0, 0, 0). The room measures 8.988 × 3.500 × 15.479 m in glTF XYZ, with +Y up and the playing floor at Y = 0.

| Object | Mesh | Material | Old triangles | New triangles | Shells |
| --- | --- | --- | ---: | ---: | ---: |
| `hard` | `hard` | `solid` | 20,012 | 25,252 | 77 |
| `hard-light` | `hard.001` | `lit_shine` | 240 | 880 | 4 |

81 loose shells, counted per object after joining coincident positions across UV and normal splits. Joining the shade and bulb rims across objects gives 77.

| Object | Minimum in both files | Maximum in both files | Largest change |
| --- | --- | --- | ---: |
| `hard` | (-4.4940, -0.1000, -7.4940) | (4.4940, 3.4000, 7.9850) | 0.0000 m |
| `hard-light` | (-2.3951, 2.5000, -3.5000) | (2.3951, 2.6800, 3.5000) | 0.0000 m |

The exported mesh passed checks for normals, UVs, duplicate triangles and intersections. The open perimeter below the floor is intentional. No cameras, scene lights, morphs, vertex colours or Draco.

## Art review

I kept the open ends and the asymmetric pipe controls. The tile joints are painted on a continuous floor. The cut rounds repeat a few grain patterns up close, and the copper glints stay fixed when the camera moves.

Rebuild with `node blender.mjs make.py`. The built-in image tool supplied the concept and the surface swatches. Their prompts are in `concept.txt`.
