# Moku

3,498 triangles · 2 closed loose shells · one 1024 × 1024 RGB JPEG at quality 98

The wooden driver and the tape-dispenser kart each form one continuous surface. The wheel rim, column, cutter, reel and bumpers join the kart. The separate road wheels are omitted. The 24 UV islands cover 81.6% of the atlas with a minimum gap of 9.0 px. The shortest mesh edge is 9.17 mm. Rest height matches the reference at 1.35156 m, from 0.22998 to 1.58154 m on the GLB Y axis.

## File comparison

Reopened `refs/kart-moku.glb` and `out/lh-blotter-kart-moku.glb`. The two files match on the following checks.

- Both the mesh and its node are `cart` under `driver`.
- Both skeletons have `cart`, `body`, `head`, `armL`, `armR` in skin order. Bone transforms and inverse bind matrices match exactly.
- Both use `solid`. The original unused `wax` material entry is preserved.
- All five action names, sample times, values and interpolation modes match byte for byte. The times below are in seconds. The span runs from the first to the last key across all channels.

| Action | Keys in both files | Original span | New span |
|---|---:|---:|---:|
| air | 0.000000–0.375000 | 0.375000 | 0.375000 |
| cheer | 0.041667–1.125000 | 1.083333 | 1.083333 |
| hit | 0.041667–1.458333 | 1.416667 | 1.416667 |
| idle | 0.041667–2.791667 | 2.750000 | 2.750000 |
| lean | 0.041667–1.291667 | 1.250000 | 1.250000 |

## What still bothers me

The source leans the hands across a fixed wheel. The grip can clip through the wheel during `lean` and briefly during `hit`. The fingers press into the head in `cheer`. I kept the original motions and steering position.

Rebuild with `node blender.mjs make.py`. The turnaround and its built-in image tool prompt are saved as `concept.png` and `concept-prompt.txt` alongside the scripts.
