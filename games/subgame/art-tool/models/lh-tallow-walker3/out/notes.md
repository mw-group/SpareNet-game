# Tallow Walker III

- 3,196 triangles. Body 3,180, eye lights 16.
- 3 shells across the two objects after welding UV seams. One continuous body including the pouch, plus two eye inlays. Their rims meet edge to edge and form one closed surface when welded.
- One 1024 × 1024 base color JPEG, quality 98. 54 UV islands, 11.4 px minimum separation, 61.4% coverage before padding.
- 1.993652 m tall, matching the original span. Soles at zero. At most 3 weights per vertex.

## File comparison

Read both GLBs. Meshes `body` and `glow`, materials `wax` and `eyes_shine`, all 20 bone names, hierarchy, rest transforms and inverse binds match. All six sampled actions match byte for byte in their time and value buffers.

root, hips, spine, chest, neck, head, jaw, flame, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR

Lengths run from the first to the last key. Both files start at 0.041667 s.

| Action | Original length (s) | Export length (s) | Last key in both (s) |
| --- | ---: | ---: | ---: |
| attack | 1.500000 | 1.500000 | 1.541667 |
| hit | 0.500000 | 0.500000 | 0.541667 |
| idle | 3.250000 | 3.250000 | 3.291667 |
| melt | 1.416667 | 1.416667 | 1.458333 |
| rise | 1.583333 | 1.583333 | 1.625000 |
| walk | 1.500000 | 1.500000 | 1.541667 |

## Limitations

The fingers look angular close up. The original melt and rise cross the ankles and flatten the rig. The legs and hem intersect during that fold, with some contact around the neck. Frame checks found no intersections in idle, walk, attack or hit.
