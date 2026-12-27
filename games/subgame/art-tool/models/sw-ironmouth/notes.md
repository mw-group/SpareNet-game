# The Chain · Openings

| Model | Triangles | Closed shells | Loose shells |
|---|---:|---:|---:|
| sw-oval | 420 | 1 | 0 |
| sw-oval-far | 88 | 1 | 0 |
| sw-round | 300 | 1 | 0 |
| sw-round-far | 68 | 1 | 0 |

All four GLBs contain the original 1024 × 1024 JPEG. The build compared each embedded buffer byte for byte with `refs/chainset.jpg`.

**SHA-256** `6b8ec60d4aab4928db6a3b55da9e6314166fa662a5cb0e63d67701bb36180792`

The near openings have 44 and 32 silhouette segments. Both distances keep the same clear spans of 9 × 3.5 m and 3.7 × 3.7 m. The rivets are painted into the supplied iron.

| 40 views per pair | Lowest silhouette IoU | Mean brightness, near / far (0–255) |
|---|---:|---:|
| sw-oval | 94.2% | 100.1 / 99.1 |
| sw-round | 93.7% | 98.3 / 97.9 |

The far versions lose some of the rubbed line and the rivet detail. I can still see short flats across the far circle at steep angles when enlarged.

Rebuild with `node blender.mjs make.py`. The sheet uses emission renders of the reimported GLBs.
