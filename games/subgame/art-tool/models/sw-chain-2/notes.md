# The Chain · II

Counts and mean RGB values (0–255) are near / far. Overlap is the intersection over union of occupied pixels, including the gaps, across six orthographic views.

| Part | Triangles | Shells | Mean RGB | Overlap |
| --- | ---: | ---: | ---: | ---: |
| sw-ropechair | 300 / 60 | 1 / 1 | 111.7 / 108.0 | 60.3–89.0% |
| sw-brokensteps-low | 256 / 44 | 1 / 1 | 98.2 / 97.5 | 32.9–80.8% |
| sw-brokensteps-high | 260 / 44 | 1 / 1 | 98.3 / 95.8 | 35.2–67.8% |
| sw-grips | 140 / 28 | 1 / 1 | 96.1 / 92.8 | 38.7–73.7% |
| sw-scrapings | 160 / 32 | 1 / 1 | 91.8 / 92.4 | 72.4–90.5% |

All ten files use one 1024 × 1024 JPEG. Each embedded image was extracted and compared byte for byte with `refs/chainset.jpg`. The SHA-256 for the source and every copy is `2bc6030590eb2239f2c527c8abf8fd13eed9031dc9ba697a7f78a1cc62fe38a0`.

Blender reimport found one connected surface per file. Only the two stringer sockets at each landing are open. Their near and far edges coincide. The landing dimensions were inferred from the accepted sheet because no first-set mesh was supplied.

**Remaining issues**  
The 85% minimum is missed. At 45 m the stair switch is visible against sky. The far decks close the tread gaps, the rail ends taper, the chair straps merge, the wrist loops lose their holes and the curls flatten. Some brush marks on the far decks read larger. I would keep the near parts longer in exposed views.

Rebuild with `node blender.mjs make.py`. The unlit sheet is rasterized from the finished GLBs. The 45 m comparison is in `tmp/45m.png`.
