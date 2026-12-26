# The Reader

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
| robe-head | 1,186 | 1 |
| robe-body | 2,570 | 1 |
| robe-arms | 884 | 2 |
| robe-legs | 972 | 1 |
| **Total** | **5,612** | **5** |

One 768 × 768 unlit JPEG covers all four pieces. The 32 UV islands use about 82% of the atlas, with 10 px gutters. The forearms are separate. Each other mesh is continuous.

The rig keeps all 32 hero joints and the original inverse binds. No motions are embedded. The sheet uses a relaxed standing pose and three rear views at 5 m.

## Fit and limitations

The robe cleared both pairs of trousers in 475 samples across ready, run, roll, heavy, climb and sit-down. To clear the tucked heel, the rear panel flares farther than I wanted in profile. The skirt can stretch into sharp folds. The hood and collar can intersect in the roll, and bent forearms can clip the sleeves or waist.

The last Blender render predates two small changes. I inset 12 vertices under the sleeves by up to 2.25 mm and restored the source face weights. Blender then failed at startup. Direct GLB checks found a minimum rest gap of 10.04 mm between interchangeable pieces.

Rebuild with `node blender.mjs make.py`. The build uses the supplied references, `concept.png` and the fitted cloth weights in `drape.json`.
