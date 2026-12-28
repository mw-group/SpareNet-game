# Ebb Court

5,584 triangles · 2 closed shells (continuous player and flower) · 1024 × 1024 embedded JPEG, quality 98. The 57 UV islands have a minimum gap of 8.54 pixels. Rest height is 1.783203 m, with soles at zero.

## File comparison

Read back `refs/man0a.glb` and `out/lh-ebbcourt.glb`. Both contain mesh `soft` with material `wax`. All 14 bone names, rest transforms, inverse binds and all 13 sampled clips match exactly. Maximum active influences per vertex is 2.

hips, chest, head, tail, armL, foreL, handL, armR, foreR, handR, legL, shinL, legR, shinR

Durations are last key minus first key, in seconds. Takes with a nonzero start keep their original timestamps.

| Motion | Reference | Export | First key in both |
| --- | ---: | ---: | ---: |
| block | 0.875000 | 0.875000 | 0.000000 |
| cheer | 1.083333 | 1.083333 | 0.041667 |
| clap | 1.291667 | 1.291667 | 0.000000 |
| dive | 1.291667 | 1.291667 | 0.000000 |
| glad | 1.625000 | 1.625000 | 0.000000 |
| idle | 3.291667 | 3.291667 | 0.000000 |
| pass | 0.791667 | 0.791667 | 0.000000 |
| ready | 2.041667 | 2.041667 | 0.000000 |
| run | 0.583333 | 0.583333 | 0.041667 |
| sad | 1.875000 | 1.875000 | 0.000000 |
| serve | 1.458333 | 1.458333 | 0.000000 |
| set | 0.791667 | 0.791667 | 0.000000 |
| spike | 1.083333 | 1.083333 | 0.041667 |

## Artist's notes

The smile stays fixed during `sad`. The shoulders pinch at full reach. The hand or forearm briefly clips the hair or face during `glad`, `serve` and `spike`.

Rebuild from the workspace with `node blender.mjs make.py`.
