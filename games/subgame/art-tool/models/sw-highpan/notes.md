# The High Pan

| File | Triangles | Loose shells | Stroke coverage |
| --- | ---: | ---: | ---: |
| sw-highpan.glb | 420 | 17 | 26.3% |
| sw-highpan-far.glb | 118 | 4 | 26.6% |

Both files share a 1024 × 1024 JPEG. The 14 pale and 6 black brush strokes cover about a quarter of the underside at half opacity or greater. On a 0–255 scale the wash averages 75, the shadow under the lip 45, the pale paint 170 and the ink 30.

The finest bristle gaps still merge near the far edge at shallow angles.

The comparison crop comes from the 35° view. Both ground views keep 40% contrast. The inside camera is 112 m below the rim so that the opposite edge sits at 25°.

Run `python3 verify.py` to compare against the input files in `art/projection/`. All 30,908 mesh bytes, including the UVs, match. `proof.json` beside the script records the hashes.
