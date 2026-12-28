# Tallow walker 1

3,182 triangles (3,166 body, 16 glow). One 1024 × 1024 JPEG in both base colour slots. 50 UV islands cover 82.6% of the atlas with at least 11 px between islands.

3 loose shells across the two mesh objects. The body is continuous. Two lit eye patches meet open socket rims with identical positions and weights. The complete surface is closed when welded across the material boundary. At most 4 weights per corner.

Standing height is 1.897418 m in both files. The old soles dipped 16.45 mm below ground. I set the soles on the ground and carried that height into the candle, keeping the joint positions.

## Binary comparison

Read `refs/walker1.glb` and `out/lh-tallow-walker1.glb` after export. All 20 bone names, node transforms, hierarchy and inverse bind matrices match. Both mesh names match (body, glow). Both material names match (wax, eyes_shine).

root, hips, spine, chest, neck, head, jaw, flame, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR

All six action names match. The original sampled channels, times and values are identical.

| Action | Source (s) | Export (s) |
| --- | ---: | ---: |
| attack | 1.500000 | 1.500000 |
| hit | 0.500000 | 0.500000 |
| idle | 3.250000 | 3.250000 |
| melt | 1.416667 | 1.416667 |
| rise | 1.583333 | 1.583333 |
| walk | 1.500000 | 1.500000 |

## Limitations

At 48 checks per second, the reimported body showed no intersections in idle, walk, attack or hit. The shoulder narrows at the top of attack. In melt and rise the rig crosses the ankles and flattens the figure. The boots, bent legs, apron and tucked head intersect during that compression. The painted pocket and tapers read best from the front.
