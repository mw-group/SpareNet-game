# Weighing Gate · Wall ruins

| Model | Triangles | Shells | Pixels/m | Max UV stretch |
| --- | ---: | ---: | ---: | ---: |
| sw-buttress.glb | 104 | 1 | 100–152 | 1.373× |
| sw-buttress-far.glb | 34 | 1 | 101–138 | 1.339× |
| sw-buttress-high.glb | 163 | 1 | 100–152 | 1.354× |
| sw-buttress-high-far.glb | 34 | 1 | 101–129 | 1.347× |
| sw-breach.glb | 280 | 1 | 101–152 | 1.333× |
| sw-breach-far.glb | 56 | 1 | 100–146 | 1.351× |

Each file contains one connected surface with no loose pieces. Only the wall contact and the base 0.30 m below grade are open. The two accepted breach files are unchanged.

All six embedded 1024 × 1024 JPEGs match `refs/gate.jpg` byte for byte. SHA-256 for the source and each extracted image is `0e32193997fe21b382f0e7b2c615ef5570dd50a695a4e665d09f26182616df03`. Faces intentionally reuse the same trims.

The 40 × 12 m wall views are from 25 m and 8 m, with a 1.8 m figure. Only the surroundings receive light. The individual views show unlit colour. The separate profile review used a 14 m wall.

Projected silhouette overlap on a 5° grid plus finer steep views reached a minimum of 92.4% for the standard pair and 87.7% for the high pair. Both stayed above 94% at level angles. Run `python3 angles.py` to repeat the comparison.

The far meshes soften the chipped crests. The tall far mesh loses the left recess and the crack, most visible in a grazing view. The far breach retains its original simplified rubble.
