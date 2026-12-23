# Slatemoor quarry works

All 16 files embed the same 1024 × 1024 JPEG. The unlit sheet uses a 512 × 512 copy. Shell counts join matching positions across UV seams.

| Model | Triangles / limit | Loose shells |
| --- | ---: | ---: |
| m2-mouth | 1478 / 1500 | 19 |
| m2-mouth-far | 110 / 110 | 1 |
| m2-gatepost | 673 / 700 | 6 |
| m2-gatepost-far | 60 / 60 | 1 |
| m2-crane | 456 / 460 | 11 |
| m2-crane-far | 60 / 60 | 1 |
| m2-tub | 434 / 520 | 5 |
| m2-tub-full | 569 / 620 | 8 |
| m2-rail | 96 / 96 | 8 |
| m2-saw | 384 / 420 | 8 |
| m2-lamp | 260 / 260 | 8 |
| m2-flame | 30 / 32 | 1 |
| m2-trough | 216 / 220 | 1 |
| m2-sluice | 322 / 380 | 4 |
| m2-board | 198 / 200 | 3 |
| m2-sluice-wheel | 300 / 300 | 1 |

The two board rods straddle the centreline of the single reference rod. The lamp cage is open for the separate flame. Ground skirts are cropped only for the sheet.

The heather still looks faceted up close. At 60 m the mine softens and the crane loses some of its winch and foot silhouette. I checked stills at a simulated 60 m. The transition still needs an in-game motion test.

Run `node blender.mjs make.py` in the parent directory to rebuild from the three source paintings. Add `-- audit proof` to inspect the geometry and reimport each export. `python3 verify.py` checks the GLBs against the original files in `refs/`.

The paintings details rock trims lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
