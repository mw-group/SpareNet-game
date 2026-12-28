# Crust

3,198 triangles. One embedded 1024 × 1024 base-colour JPEG, quality 98. The 47 UV islands have a minimum gap of 9.4 pixels and no overlaps.

| Mesh | Triangles | Loose parts | Material |
| --- | ---: | ---: | --- |
| body | 2,382 | 1 | wax |
| glow | 16 | 2 | eyes_shine |
| shell | 800 | 1 | wax |

Four loose parts across the three objects. The two eye inserts share their rims with the face, leaving two closed surfaces when matching positions are welded. The removable wax shell is the second surface.

## GLB comparison

I read both files. All three mesh names and both material assignments match. The 20 bone names, hierarchy, rest transforms, inverse bind matrices and sampled animation channels match exactly.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `flame`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`

| Action | Reference seconds | Export seconds |
| --- | ---: | ---: |
| attack | 1.833333 | 1.833333 |
| hit | 0.500000 | 0.500000 |
| idle | 3.750000 | 3.750000 |
| melt | 1.416667 | 1.416667 |
| rise | 1.583333 | 1.583333 |
| walk | 1.833333 | 1.833333 |

Durations run from the first sample to the last. Both figures measure 2.10763 m from sole to wick. I took up the reference’s 16.7 mm of below-floor depth in the candle so the new soles sit at zero.

## Review

The shoulders compress on the overhead swing. The boots and apron still intersect during the tight fold in melt and rise, where the original rig crosses the feet and flattens the body. Frame checks found no self-intersections in attack, hit, idle or walk.

The sheet uses flat texture renders of the exported GLB. For the top row I eased the arms toward idle so the silhouettes fit. The lower row shows one frame from each original action.
