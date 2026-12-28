# Hearthvale

| Model | Triangles | Connected shells | Extra loose shells |
| --- | ---: | ---: | ---: |
| peaks.glb | 496 | 1 | 0 |
| hills.glb | 496 | 1 | 0 |
| hamlet.glb | 694 | 1 | 0 |

All three use the same embedded 1024 × 1024 JPEG and one unlit Base Color material. The window glow is painted and follows the time-of-day tint.

The 160 m and 80 m radii follow the ridge crests. Rotate four copies in 90° steps around the origin. The ends are open to meet the next segment. All bases are open at −0.10 m.

I can spot the repeated spruce groups when looking around the full ring. At 200 m the chalet flowers and tracks fade before the windows and roofs do.

Rebuild from the project folder with `node blender.mjs make.py`. The six source paintings live in `paint/`.
