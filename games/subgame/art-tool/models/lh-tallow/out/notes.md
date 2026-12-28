# Tallow

3,200 triangles. The continuous `body` has 3,184 and `glow` has 16. There are 3 connected shells after welding UV seams within each object, one body and two eye inlays. The rims meet edge to edge.

One 1024 × 1024 JPEG, quality 97, shared by `wax` and `eyes_shine`. The islands use 87.4% of the atlas with at least 10 px between charts. The minimum rest clearance between triangles without a shared vertex is 4.47 mm. Maximum 3 bone weights per vertex.

The full height matches at 1.995429 m. I placed the soles at zero. The source extends 17.35 mm below zero.

## GLB comparison

I read `refs/walker0.glb` and `out/lh-tallow.glb`. The mesh names (body, glow), 20 bone names, hierarchy, rest transforms, inverse bind matrices, and all six sampled actions match. All animation channels, time arrays, and values are identical. Both files start each clip at frame 1 at 24 fps.

| Motion in both files | Reference length | Export length |
|---|---:|---:|
| attack | 1.500000 s | 1.500000 s |
| hit | 0.500000 s | 0.500000 s |
| idle | 3.250000 s | 3.250000 s |
| melt | 1.416667 s | 1.416667 s |
| rise | 1.583333 s | 1.583333 s |
| walk | 1.500000 s | 1.500000 s |

The matching bones are root, hips, spine, chest, neck, head, jaw, flame, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR.

## Limits

The sleeves look a little stretched in profile. I found no self-intersections in the rest pose or at any whole frame of idle, walk, hit, or attack. In melt and rise the original ankle paths cross and the rig flattens. The boots and coat overlap and the chin presses into the collar during that fold.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The script uses the local concept and three detail paintings as projection sources. The built-in image tool prompts are in `concept-prompt.txt`.
