# Canyon research station

All ten models embed the same 1024 × 1024 JPEG. The Station material uses only Base Color. Repeated faces share UVs, with eight pixels between atlas regions.

| Model | Triangles | Limit | Shells | Width × depth × height (m) |
| --- | ---: | ---: | ---: | --- |
| crate | 386 | 400 | 1 | 1.200 × 1.200 × 1.200 |
| crate-low | 392 | 400 | 1 | 1.600 × 1.000 × 1.000 |
| crate-steel | 570 | 600 | 1 | 1.992 × 0.996 × 1.000 |
| container | 846 | 900 | 1 | 3.000 × 2.400 × 2.500 |
| barrel | 348 | 350 | 1 | 0.604 × 0.600 × 0.898 |
| barrel-three | 700 | 700 | 5 | 1.300 × 1.300 × 1.050 |
| barrier | 292 | 300 | 1 | 2.200 × 0.600 × 1.000 |
| sandbags | 894 | 900 | 18 | 2.390 × 0.716 × 1.011 |
| pallets | 476 | 500 | 6 | 1.212 × 1.013 × 1.000 |
| gold | 696 | 700 | 9 | 1.400 × 0.900 × 1.300 |

The three drums use a square 1.30 m pallet. Shell counts treat UV splits as shared edges. The cage and tray form one shell, with four wheels, three bags and one stepped stack of bullion.

## Close-up limits

The repeated grain and canvas folds are visible up close. Some of the money bags, sandbag ends, fork openings, trim and undersides fall below 5 px/cm. The chest ribs and most of the container corrugations rely on painted depth at grazing angles.

Rebuild from the project folder with `node blender.mjs make.py`. The script bakes the atlas from the included source plates, exports the models and renders the sheet.
