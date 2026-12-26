# The Reader

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
| robe-head | 1,186 | 1 |
| robe-body | 2,570 | 1 |
| robe-arms | 884 | 2 |
| robe-legs | 972 | 1 |
| **Total** | **5,612** | **5** |

One unlit 768 × 768 JPEG, 224,136 bytes. The 32 UV islands cover 81.5% of the atlas. Only the two forearms are separate.

## Preservation check

`python3 make.py --verify` compares the output with `accepted.glb`. All 25 non-image buffer views match byte for byte, including UVs, indices, normals, positions, weights, joint indices and inverse binds. Only the JPEG, padding and packing offsets or lengths changed. Both files have 32 joints and no motion clips.

The 216,316 non-image binary bytes in each file have the same SHA-256 digest.

`e0c3539ee7ab1636005b1e6add4de1b7f6225195e7d4a6a1572e80e8b773eb0f`

The face, hair, forearms and hands match exactly across 80,107 decoded RGB pixels including margins.

## Review

`python3 make.py` rebuilds the repaint and renders the sheet in NumPy. The 5 m views look down 20°. All six poses use the original hero’s motion data.

The rear skirt still flares in profile and stretches sharply during the roll. The unchanged ink cuff keeps its bright side highlight.
