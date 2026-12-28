# Ebbcourt · man3a

5,544 triangles · 1 closed shell after welding UV splits · 2 weights per vertex at most.
One embedded 1024 × 1024 JPEG for base color. 41 UV islands cover 67.3% with a minimum gap of 9.3 px.
Bare feet at 0 m. Crown at 1.801758 m, matching the reference.

## File comparison

Read back `refs/man3a.glb` and `out/lh-ebbcourt-man3a.glb`. Both have the mesh and node `soft`, material `wax`, and armature `man3a`. Bone names, hierarchy, rest transforms, and inverse bind matrices match exactly.

Both files have these 14 bones in skin order.

`hips`, `chest`, `head`, `tail`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `legR`, `shinR`.

All 13 action names, channels, sample times and values match exactly. Durations run from first to last sample. All times are in seconds.

| Action | Start | End | Reference duration | Export duration |
|---|---:|---:|---:|---:|
| block | 0.000000 | 0.875000 | 0.875000 | 0.875000 |
| cheer | 0.041667 | 1.125000 | 1.083333 | 1.083333 |
| clap | 0.000000 | 1.291667 | 1.291667 | 1.291667 |
| dive | 0.000000 | 1.291667 | 1.291667 | 1.291667 |
| glad | 0.000000 | 1.625000 | 1.625000 | 1.625000 |
| idle | 0.000000 | 3.291667 | 3.291667 | 3.291667 |
| pass | 0.000000 | 0.791667 | 0.791667 | 0.791667 |
| ready | 0.000000 | 2.041667 | 2.041667 | 2.041667 |
| run | 0.041667 | 0.625000 | 0.583333 | 0.583333 |
| sad | 0.000000 | 1.875000 | 1.875000 | 1.875000 |
| serve | 0.000000 | 1.458333 | 1.458333 | 1.458333 |
| set | 0.000000 | 0.791667 | 0.791667 | 0.791667 |
| spike | 0.041667 | 1.125000 | 1.083333 | 1.083333 |

## Limitations

The underarms pinch and overlap on high reaches, and the shorts can clip in the deepest dive recovery. The left hand clips the hair during parts of `glad`, `serve` and `spike`. The painted smile stays fixed during `sad`.

Rebuild with `node blender.mjs make.py`.
