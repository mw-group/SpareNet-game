# room0 · Bathhouse hall

**13,568 / 13,610 triangles** · 2048 × 2048 solid and 1024 × 512 lantern paper · 2 embedded RGB JPEGs. Charts have 12 px gutters with edge extension. Repeated parts share UVs.

## File comparison

`verify.py` read both GLBs. Object, mesh and material names match, as do both bounding boxes, with zero change on every axis. The origin is (0, 0, 0) on the floor in both files. Both use identity node transforms and +Y up. Blender −Y faces glTF +Z. Overall width × height × depth is 9.100 × 3.640 × 15.192 m.

| Object | Mesh | Material | Ref tris | New tris | Shells | Both files, glTF XYZ bounds in metres |
|---|---|---|---:|---:|---:|---|
| `hard` | `hard` | `solid` | 9872 | 12544 | 3 | (-4.550, -0.100, -7.596) to (4.550, 3.540, 7.596) |
| `hard-light` | `hard.001` | `lit_shine` | 600 | 1024 | 34 | (-3.150, 0.350, -5.840) to (3.150, 2.740, 5.840) |

After rejoining UV and normal splits by position, there are 37 loose shells counted within the two objects. The glowing object contains 32 paper panes and two lantern globes. Across material boundaries the assembled room forms **1 connected surface**. Only the underside of the floor is open.

The exported mesh passed checks for normals, UVs, edge orientation, duplicate triangles, nonadjacent intersections and parallel faces overlapping within 5 mm. Minimum edge length is 10.00 mm. No vertex colours, cameras, lights, morphs or compression extensions. The 1600 × 2014 sheet uses unlit renders of the reimported file.

## Fit and limitations

Height probes passed at the floor (0 m), rug (0.020 m), tatami (0.270 m), bench (0.435 m) and counter (0.900 m). The open ends and central lane are clear. The reference contains no playing table. I supported the two overhanging lamps within their footprints, spaced bottles clear of towels and fitted curved hangers above the beams.

From above, the timber grain repeats. The painted drawer pulls lose relief at grazing angles. Narrow board gaps and decorative trim are painted.
