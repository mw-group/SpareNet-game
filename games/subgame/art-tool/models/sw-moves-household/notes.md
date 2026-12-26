# The Household · First shape

17 new motions at 30 fps. The original 6,948 triangles, 14 meshes, 33 connected shells including four spare stumps, one embedded 1024 × 1024 JPEG, two materials and 35 joints are unchanged. The source scene, skin, rest transforms and first 1,055,940 binary bytes match the reference.

## Playback

Keep the spare stumps hidden until they replace their matching legs. Use the F1 swap for `limp1` and its idle, both front swaps for `limp2` and its idle. The injury proofs use F1. Visibility remains game controlled. Travel is also external. The root stays at zero throughout.

## Measurements

Checked 1,241 whole frames including endpoints, 2,055 baked sample times and quarter frames. The table gives maximum planted sole drift with travel added, deepest visible point below ground, and the fastest interval midpoint for each blow. Strike markers are the leading sill lip, the three stamping ankles, the four sets of fingertips and the deck centre.

| Action | Seconds | Drift mm | Below mm | Peak speed |
|---|---:|---:|---:|---|
| notice | 2.00 | 3.03 | 1.66 |  |
| lurch | 3.10 | 4.31 | 4.10 | 1.359 s at 30.0 m/s |
| kick | 1.80 | 2.71 | 2.40 | 0.957 s at 21.2 m/s |
| kick2 | 2.20 | 3.34 | 2.55 | 0.857 s at 21.2 m/s |
| grab | 2.80 | 3.60 | 0.77 | 1.337 s at 35.7 m/s |
| grab-hold | 1.20 | 3.23 | 1.02 |  |
| sit | 3.70 | 3.79 | 3.02 | 1.629 s at 27.0 m/s |
| catch | 2.00 | 4.45 | 4.88 |  |
| hurt | 0.60 | 2.19 | 1.68 |  |
| open | 2.60 | 3.54 | 0.94 |  |
| killed | 1.60 | 2.66 | 0.04 |  |
| rise | 1.40 | 3.96 | 0.87 |  |
| limp1 | 2.00 | 3.48 | 1.06 |  |
| limp2 | 2.00 | 1.05 | 0.91 |  |
| limp1-idle | 4.00 | 0.21 | 0.04 |  |
| limp2-idle | 4.00 | 0.10 | 0.00 |  |
| collapse | 3.80 | 2.97 | 2.76 |  |

- The ram lip centres at 0.59 m on frame 44. Each stamp lands all three ankles at 3.40 m from centre. At the grab handoff the finger pads average 4.38 m forward and 1.34 m high.
- The high sit reaches 2.40 m. The fallen sill clears the ground by 2.0 mm. The final board height is 0.120 m.
- All 105 translation, rotation and scale channels per action are linear. Every specified join matches exactly, allowing quaternion sign. All four loops close exactly. The largest local velocity mismatch is 4.1e-07 per frame including quaternion tangent error.
- With travel of 5 m over 1.05–1.60 s or 1.9 m/s for the limps, the worst drift across all clips is 4.45 mm. The sole test includes four subdivisions of every key interval. Even including hidden substitutes the deepest point is 5.53 mm below ground.
- No knee changed sides relative to its outward pole. A triangle overlap test found no limb crossing the cabin at any baked sample from frame 1 onward. The required `count` pose already overlaps the belly under the apron. This clears within the first frame of `notice`.
- Blender 5.1 reimported all 17 actions. The largest joint position difference from the independent glTF player was 0.006 mm across all whole frames.

## Limits

The table shares the deck bone. At the end of `collapse` the boards are at 0.120 m and the old tabletop remains visible as a round patch 18 mm above them. The cloth at the hips pinches under full compression. The rig moves each roof half as one piece and closes each hand as a unit.

Rebuild with `node blender.mjs make.py`. The three-view review strips are in `tmp/` with the prefix `film-`.
