# Six-sided town

All ten GLBs use one byte-identical 1024 × 1024 JPEG at quality 100. Each file embeds one image and one texture. Repeated details reuse UVs. Separately painted regions have at least 12 pixels between them. The only texture input is Base Color.

## Export checks

The build compared each exported file against the same name in `refs/`. Dimensions use Blender X × Y × Z in millimetres. The error column gives the largest difference between corresponding minimum or maximum coordinates, including the individual glow objects. All object origins are (0, 0, 0) with identity transforms in both files. The GLBs use metres and +Y up.

| File | Triangles / cap | Shells | By object | Size in mm | Max error in mm | Names matched | Origin |
|---|---:|---:|---:|---|---:|---|---|
| ice | 222 / 230 | 1 | 1 + 1 | 968 × 968 × 113.357 | 0.0000 | S + L | Match |
| water | 976 / 990 | 1 | 3 + 1 | 964 × 964 × 160 | 0.0000 | S + L | Match |
| pad | 334 / 370 | 1 | 1 | 816 × 816 × 54 | 0.0000 | S | Match |
| bridge | 444 / 460 | 1 | 1 | 883.259 × 926.14 × 94.785 | 0.0000 | S | Match |
| button | 468 / 470 | 1 | 1 + 5 | 608 × 608 × 140 | 0.0001 | S + L | Match |
| buttonOn | 468 / 470 | 1 | 1 + 5 | 608 × 608 × 60 | 0.0001 | S + L | Match |
| gate | 1388 / 1410 | 1 | 1 | 608 × 636 × 580 | 0.0001 | S | Match |
| gateOpen | 552 / 620 | 12 | 12 | 616 × 616 × 30 | 0.0000 | S | Match |
| crate | 1726 / 2000 | 1 | 1 | 704 × 704 × 542 | 0.0000 | S | Match |
| posts | 632 / 640 | 4 | 4 | 942.055 × 940.141 × 684 | 0.0002 | S | Match |

S means object `hard`, mesh `hard`, material `solid`. L means object `hard-light`, mesh `hard.001`, material `lit_shine`. The exporter preserves normals and UVs, omits vertex colours and compression, and sets `KHR_materials_unlit`.

Shells count connected surfaces after joining coincident positions across UV and material boundaries. The next column counts the solid and glow objects independently. The two leaves and flower join the pond at the waterline. Each paw has a heel and four toes fitted into the plate. The only physically separate parts are the twelve retracted gate sockets and four posts.

The shortest exported edge measures 10.05 mm. The checks found no open edges, winding errors, degenerate triangles or intersections between triangles without shared vertices. The 5 mm spacing check found no overlapping, similarly oriented faces on separate parts of a surface.

## Art review

The large views use separate framing. The bottom strip shows all ten at one scale, 106 pixels per metre, with a 10 m orthographic camera. Contact shadows appear only on the sheet. The facets on the paw toes and post caps show at close range. The smallest stitching on the pad fades in the distance.

Rebuild with `node blender.mjs make.py`. Add `-- audit` for the four elevation views and larger detail renders in `tmp/`.
