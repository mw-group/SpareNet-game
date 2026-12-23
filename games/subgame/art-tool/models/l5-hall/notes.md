# The Great Post Office

Each file embeds the same 1024 × 1024 JPEG. All use one opaque material `set`, one mesh `hard` and no vertex colours. Shell counts use connected mesh edges before UV and normal splits.

| Model | Triangles | Shells |
|---|---:|---:|
| m5-front | 3200 | 48 |
| m5-front-far | 184 | 1 |
| m5-wall-high | 504 | 1 |
| m5-wall-high-far | 58 | 1 |
| m5-wall-long | 288 | 1 |
| m5-wall-long-far | 34 | 1 |
| m5-wall-end | 288 | 1 |
| m5-wall-end-far | 26 | 1 |
| m5-arch | 520 | 2 |
| m5-arch-far | 44 | 1 |
| m5-wall-low | 180 | 1 |
| m5-floor | 24 | 1 |
| m5-stairs | 298 | 1 |
| m5-gallery | 297 | 14 |
| m5-pillar | 228 | 1 |
| m5-hand | 40 | 1 |

The quill is a separate part and the dial is bare for the game to drive. The dial is centred at (0, 9.60, 2.348) in glTF. The fit test places the quill pivot at (0, 9.60, 2.42). Walkable wall heights are 1.51, 3.41, 4.61 and 7.10 m. The gallery deck and final tread meet at 3.40 m. Buried bases are open.

## Reservations

The far bakes soften the bramble and the small arch seal. At a steep angle the simpler roof edges are easier to spot. The masonry repeat shows most along a long run of wall. The broken wall caps keep their level walking surfaces, so their damage is mostly at the edges.

Rebuild in the project folder with `node blender.mjs make.py`. The sheet uses the installed Python 3 and Pillow.

The paintings ornaments swatches lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
