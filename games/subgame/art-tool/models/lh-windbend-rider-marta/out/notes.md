# Marta · Windbend

3,998 triangles across `frame` (3,932) and `frame-light` (66). One embedded 1024 × 1024 JPEG supplies both `solid` and `lit_shine`. The 51 UV islands use 72.9% of the map with at least 11.0 px between bounding boxes.

24 loose shells after welding UV splits per object. The rider is one continuous shell. The motorcycle has 21 solid parts and 2 lamps. The two lamps share their rims with the bodywork, giving 22 connected surfaces if the two objects are welded together. Wheels are external.

## GLB comparison

Read both GLBs from disk. Both span 0.291016–1.752930 m vertically in the rest pose. Mesh names match (frame, frame-light). All 15 bone names, parent links, rest transforms and inverse bind matrices match. Maximum influences per vertex is 2.

frame, fork, hubF, hubR, hips, spine, head, armL, foreL, armR, foreR, thighL, shinL, thighR, shinR

All six names, channels, key times and sampled values match byte for byte. Durations below use the last key minus the first.

| Clip | Source range (s) | Source length (s) | Export length (s) |
| --- | ---: | ---: | ---: |
| air | 0.000000–0.375000 | 0.375000 | 0.375000 |
| cheer | 0.000000–1.041667 | 1.041667 | 1.041667 |
| fall | 0.041667–2.125000 | 2.083333 | 2.083333 |
| lean | 0.041667–1.291667 | 1.250000 | 1.250000 |
| stunt | 0.041667–0.958333 | 0.916667 | 0.916667 |
| wait | 0.000000–3.041667 | 3.041667 | 3.041667 |

## Remaining compromises

The source hands leave the grips in parts of wait, cheer and stunt. I kept that timing and placement. There is still some cloth pinching at the hips and behind the knees in stunt, and limb overlap in the tight fall tuck. The plate softens first at distance.

Rebuild with `node blender.mjs make.py`. The script imports the original rig, builds and paints the replacement, carries over the sampled tracks, then reimports the GLB for the flat-textured sheet. Add `-- inspect` for extra motion, visibility and chase-camera checks.
