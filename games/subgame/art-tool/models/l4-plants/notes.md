# The High Pass

| Model | Triangles | Loose shells |
| --- | ---: | ---: |
| m4-fir | 229 | 1 |
| m4-fir-far | 36 | 1 |
| m4-drift | 70 | 1 |
| m4-tuft | 43 | 7 |

All four files embed the same 512 × 512 JPEG. The UV islands have at least 10 pixels of separation. Each mesh is named `hard` and uses the opaque, double-sided `set` material.

Shell counts join matching positions at UV seams. The tuft has one snow cushion and six grass sheets. The far fir is closed. The buried bases on the other three models are open.

The 36-triangle fir loses some of the crown curl and fills in the gaps between boughs. I can still see the change in the 60 m Blender comparison (55° vertical field of view, 1080p). Some grass tips look thin edge-on.

Rebuild from the project folder with `node blender.mjs make.py`. The script uses `boughs.png` as the source for the painted foliage and checks the exported files.
