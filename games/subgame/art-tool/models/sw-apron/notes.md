# The Weigher

| Piece | Triangles | Shells |
| --- | ---: | ---: |
| apron-head | 1,220 | 1 |
| apron-body | 2,562 | 1 |
| apron-arms | 884 | 2 |
| apron-legs | 1,012 | 1 |
| **Total** | **5,678** | **5** |

One embedded 768 × 768 JPEG, unlit. The 67 texture charts have 8 px gutters. Shells count connected surfaces across UV seams. The two cuffs are separate. All 32 original bones are present. No clips are embedded.

## Fit

All 16 combinations cleared the adjoining pieces at rest. The outer leather sat at most 48.8 mm in front of the trousers and 49.3 mm behind them in profile.

I sampled all 190 clips at eight times each. Peak stretch was 1.960×. Estimated peaks were 37.5 mm in `great-heavy` for the leg against the apron, 33.0 mm in `pole-light1` for the forearm against the trunk and 38.4 mm in `great-light3` for the upper arm. All 1,520 samples stayed below 40 mm in those tests. The shoulder reached 15.7 mm in `axe-heavy` against the head piece. The apron reached 3.1 mm against the flask and the cuff leather reached 2.4 mm.

## Remaining issues

The sleeve still clips the hanging leather by up to 38.1 mm in `great-fall-hit`. Hand and cuff contact with the head reached 22.4 mm in `sit-down`. I kept the original fist and grip, so the fist still passes into the flask by 30.3 mm in `drink`. [Motion measurements in mm](../tmp/fit.csv)

The black masks on black have a one-pixel grey edge for visibility. Rebuild from the project folder with `python3 make.py`.

## After the second pass

The loops on the breast are gone, the straps are tied with thongs, a small balance weight hangs on the breast, and the front leather hangs between the legs as one apron. The head was brought to 1,214 triangles with art-tool/lighter.py. The body has 2,602.
