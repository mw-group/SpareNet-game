# The Low Pan

Each GLB has one connected shell, one mesh named `hard` and one unlit material named `set`. All 18 embed the identical 1024 × 1024 RGB JPEG at quality 97. The atlas uses 8 px of edge padding per trim.

| Model | Near triangles | Far triangles | Shells per GLB |
| --- | ---: | ---: | ---: |
| sw-halfdoor | 58 | 12 | 1 |
| sw-lowwindow | 54 | 12 | 1 |
| sw-brace | 52 | 12 | 1 |
| sw-lowsign | 42 | 12 | 1 |
| sw-load | 84 | 20 | 1 |
| sw-oldfloor | 198 | 20 | 1 |
| sw-pane | 28 | 8 | 1 |
| sw-pane-clean | 28 | 8 | 1 |
| sw-pane-dark | 28 | 8 | 1 |

The wall fittings have open backs. The brace is open at both ends, the glazing has no underside and the sign socket is open at the wall. The load and the cast floor are closed.

## Art review

The far sign fills the gap between its hangers with painted shadow. The far load softens the steps between courses. Both changes are easiest to see in an enlarged side view. The shallow floor relief relies on the painted highlights for most of its depth.

The sheet uses the reimported GLBs. The street, distance haze and 1.8 m figure are staging only. Run `node blender.mjs make.py` in the project folder to rebuild from the four paintings.

The paintings paint/door paint/glass paint/lead paint/timber lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
