# Six things to hold

| Model | Mesh | Triangles | Limit | Closed shells | Base color |
| --- | --- | ---: | ---: | ---: | --- |
| sw-leadcutter | great | 514 | 520 | 1 | 512 × 512 JPEG |
| sw-kindlingaxe | axe | 452 | 460 | 1 | 512 × 512 JPEG |
| sw-pushboard | board | 454 | 460 | 1 | 512 × 512 JPEG |
| sw-ropespool | spool + end | 496 + 56 | 560 | 2 | 512 × 512 JPEG |
| sw-rustknife | knife | 286 | 300 | 1 | 512 × 512 JPEG |
| sw-quilt | quilt | 412 | 420 | 1 | 512 × 512 JPEG |

Each file embeds its own image, following the later texture instruction. The spool and removable end share one material. Minimum UV gap across the set is 8 pixels.

The close views use separate enlargements. All sword, tool and traveller comparisons use 145 pixels per metre. The two-handed and shield stances are posed for the sheet. The silhouettes use 182 pixels per metre.

The loose hemp still ends in a blunt tuft up close. The folded edge of the quilt looks flatter in profile than I wanted.

Rebuild from the workspace with `./rebuild.sh`. The first stage runs `node blender.mjs make.py` and the second runs `python3 sheet.py` on the finished GLBs.
