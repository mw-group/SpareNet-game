# Hand over hand

- `body` has 1,200 triangles in one closed shell with no loose pieces. The veil, sleeves and finger cuffs share the body surface.
- One 512 × 512 JPEG supplies the unlit base colour. The 15 UV islands cover 80% of the atlas with a 9 px minimum gap.
- The resting figure measures about 1.9 m from fingertips to heels and 2.05 m including the trailing toes. Its back is 0.44 m high.
- `sw-linkedone` has 20 bones and up to three weights per vertex. Both loops run at 30 fps with a fixed root. `lies` lasts 3 s and `crawls` lasts 1.1 s. At 1.3 m/s, the largest sampled hand slip in the GLB was 1.2 mm.

The elbows look angular in profile. At 10 m the fingers around each ankle merge into a pale band. The title views have a faint ground shadow for scale. The colour and silhouette checks use plain backgrounds.

Rebuild with `node blender.mjs make.py`. Run `python3 verify.py` to check the exported skin and motion tracks without Blender.
