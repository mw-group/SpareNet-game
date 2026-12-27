# The Upside-Down

The body is one closed shell with 2,792 triangles and no detached pieces. The single 1024 × 1024 grayscale base color is embedded as a high-quality JPEG. UV islands have at least 10.38 pixels of separation. The 28-bone skin uses at most two weights per vertex.

The fixed root sits on the ceiling for `clings` (3.6 s) and `crawls` (1 s), and on the floor for `clasps` (2.4 s). All three use linear keys at 30 fps. On the exported skin, maximum sampled plant error was 1.57 mm at 2.2 m/s. The grip slid 40 mm. The 300 mm square post is a sheet guide only.

The cuffs still look angular in profile. At 10 m against black, the dark tips of the hair and fingers are the first details to disappear.

Rebuild with `node blender.mjs make.py`, then `python3 sheet.py`. Run `python3 audit.py` to check the exported skin. The distance views use a fixed camera scale of 117 pixels per metre at 3 m and 35.1 at 10 m.
