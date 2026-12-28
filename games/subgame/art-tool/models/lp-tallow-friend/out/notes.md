# Tallow · Lantern courier

4,588 triangles (4,576 body, 12 glow). One embedded 1024 × 1024 JPEG for both materials. 8.256 px minimum between UV islands. 3 closed shells after welding coincident positions across UV and material boundaries — the courier, lantern and carrying loop. Up to 3 bone weights per vertex.

## GLB comparison

Read `refs/friend.glb` and `out/lp-tallow-friend.glb`. Both measure 1.760420 m tall. The new soles sit at zero. All node names, hierarchy, rest transforms and inverse bind matrices match. Meshes `body` and `glow` use `wax` and `eyes_shine` respectively in both files.

All 19 joints match in order — root, hips, spine, chest, neck, head, armL, foreL, handL, armR, foreR, handR, lamp, legL, shinL, footL, legR, shinR, footR.

All six action names, channels, interpolation modes, sample times and sample values match exactly. Durations in seconds run from the first sample at frame 1 to the last at 24 fps.

| Action | Reference | Export |
|---|---:|---:|
| down | 3.750000 | 3.750000 |
| fall | 1.500000 | 1.500000 |
| help | 2.000000 | 2.000000 |
| idle | 3.750000 | 3.750000 |
| up | 1.250000 | 1.250000 |
| walk | 1.000000 | 1.000000 |

## What I would refine

The coat can clip into the legs and reaching sleeve in deep bends. The jaw and scarf overlap when the head dips. The fingers still look angular up close. The original fall and down actions put the lamp below the rest ground plane.
