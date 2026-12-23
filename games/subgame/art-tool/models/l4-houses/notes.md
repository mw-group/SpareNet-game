# High Pass

One 1024 × 1024 JPEG, quality 96, shared byte for byte across all twelve GLBs. One unlit material `set` and one mesh `hard` per file. Shell counts use connected components after welding coincident positions across UV seams.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
| m4-house-a | 2154 / 2400 | 19 |
| m4-house-a-far | 108 / 160 | 1 |
| m4-house-b | 2519 / 2600 | 15 |
| m4-house-b-far | 156 / 170 | 1 |
| m4-station | 2984 / 3000 | 31 |
| m4-station-far | 188 / 190 | 1 |
| m4-cabin | 960 / 1000 | 1 |
| m4-cabin-far | 68 / 70 | 1 |
| m4-mast | 1064 / 1100 | 27 |
| m4-mast-far | 80 / 80 | 1 |
| m4-bullwheel | 416 / 420 | 1 |
| m4-sock | 144 / 150 | 1 |

The sheet shows both sides at ground level. Below-ground skirts are present in the files. The far versions use small painted projections in the lower left of the same image.

The mast is the weakest distance change. Its lower frame becomes four crossed timbers and the railing disappears against sky. The station loses its thin roof rails at distance. The cabin fork reads as one grip at distance. The 60 m comparison shows these changes. I also see mirrored brushwork on long walls. Some near-model joints still overlap at timber braces, hardware and attached trim. I cannot certify the 2 cm clearance at every joint.

Rebuild with `node blender.mjs make.py` in the project directory.

The paintings materials signs lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
