# The High Pass

| Model | Triangles | Loose shells |
| --- | ---: | ---: |
| m4-fir | 229 | 1 |
| m4-fir-far | 42 | 5 |
| m4-drift | 70 | 1 |
| m4-tuft | 43 | 7 |

All four files embed the same 512 × 512 JPEG. The far fir mirrors the painted boughs within the original atlas corner, with 8.4 pixels or more between distinct UV islands. Each mesh is named `hard` and uses the opaque, double-sided `set` material.

Shell counts join matching positions at UV seams. The tuft has one snow cushion and six grass sheets. The far fir has four six-sided skirts (24 triangles), a lid under the lowest skirt (4), a four-sided trunk (8) and the folded snow and curl at the crown (6). The buried bases are open.

At 60 m, mean silhouette IoU against `m4-fir.glb` rose from **89.33%** for the old far fir to **92.66%** for the new one. The lowest new score was **92.10%**. Both tests used eight views at 45° intervals from the front, the same origin and ground clip, a 1.65 m eye height, 1080p, 55° vertical field of view and 8 × 8 samples per pixel. Mean unlit luma was 146.22 for the near fir and 146.20 for the new far fir on a 0–255 scale.

The lower snow hems still look straighter from the side at the switch. Some grass tips look thin edge-on.

The original sheet still shows the old far fir. After a full rebuild with `node blender.mjs make.py`, run `node blender.mjs far.py (see its first line) deliver` for this revision.
