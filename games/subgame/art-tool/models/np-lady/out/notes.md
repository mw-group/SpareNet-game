# The singer

- `body` is 1.72 m tall, with 3,488 triangles in one connected shell and no loose pieces.
- One embedded 1024 × 1024 JPEG supplies Base Color. The 11 UV islands cover 89% of the atlas with a 14 px gap.
- 21 bones, up to four weights per vertex, sampled at 30 fps. Loop `stand` (4 s) and `walk` (1.2 s at 0.8 m/s). Play `turn` (3 s) once and hold its last pose. The 2.5 s `bow` returns to rest.

The floor-length hem conceals the feet, so I left out shoes and checked planting on the foot bones. I'm least happy with the grouped fingertips in close-up and the way the pearls flatten when seen head-on.

Rebuild with `node blender.mjs make.py` from the project folder. The two painted studies are source assets.
