# Galley penguin

4,958 triangles · 1 connected shell · 1.13671875 m tall · 1 embedded 1024 × 1024 JPEG

The unlit colour includes feather strokes, warm bounce, occlusion and stitching. The 32 UV islands cover 62.7% of the map with a minimum gap of 11.8 pixels. The shell is closed after welding UV splits. Each vertex has at most four bone weights.

## Readback of both GLBs

- Mesh `soft` and material `wax` match in both files.
- All ten bones match in name, hierarchy, rest transform and inverse bind matrix. Both use `hips`, `chest`, `head`, `armL`, `foreL`, `armR`, `foreR`, `tail`, `legL`, `legR`.
- All seven actions have identical targets, key times and sample values. The table uses the last key time in seconds, including the original lead-in.

| Action | cook1.glb | lh-supper-cook1.glb |
| --- | ---: | ---: |
| chop | 0.458333 | 0.458333 |
| glad | 0.791667 | 0.791667 |
| haul | 0.541667 | 0.541667 |
| hold | 3.041667 | 3.041667 |
| idle | 3.041667 | 3.041667 |
| scrub | 0.625000 | 0.625000 |
| walk | 0.541667 | 0.541667 |

Direct playback at 48 Hz found 0 poses with intersections between nonadjacent triangles in 441 checks. The sheet shows chop, scrub, haul, idle, walk and glad from left to right.

## Art review

The upper arms still narrow at the highest reach in `glad`. The apron hem stretches a little on the longest stride. The pocket and trailing bow ends are painted.

Rebuild with `node blender.mjs make.py`. The concept and built-in imagegen prompt are in `concept.png` and `concept.txt` beside the script.
