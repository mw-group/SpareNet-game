# Wick

3,198 triangles · 1.995429 m tall · one embedded 1024 × 1024 JPEG (quality 98). UV coverage is 85.3% with 10 px minimum spacing between islands.

One closed surface when matching border vertices are welded. The two mesh objects contain 7 shells before joining their shared borders. The body has 1, and the glow has 6 for two pupils, the mouth, and three fissures. Each border has matching skin weights. The shortest edge in the rest pose is 8.13 mm.

## File comparison

Read back `refs/wick.glb` and `out/lh-tallow-wick.glb`. Mesh names match (body, glow). Material names match (wax, eyes_shine).

All 20 joint names, parent links, rest transforms and inverse bind matrices match. Joint order is root, hips, spine, chest, neck, head, jaw, flame, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR.

All seven action names and lengths match. The original sampled times, transforms and interpolation are preserved. Durations below run from first key to last key, in seconds.

| Action | Reference | Export |
| --- | ---: | ---: |
| attack | 1.500000 | 1.500000 |
| burst | 1.166667 | 1.166667 |
| hit | 0.500000 | 0.500000 |
| idle | 3.250000 | 3.250000 |
| melt | 1.416667 | 1.416667 |
| rise | 1.583333 | 1.583333 |
| walk | 1.500000 | 1.500000 |

## Limitations

The shoulder folds pinch slightly at the top of attack. The legs and boots clip through each other when they cross in melt and rise. I kept the original motion, including its vertical squash to 5%.
