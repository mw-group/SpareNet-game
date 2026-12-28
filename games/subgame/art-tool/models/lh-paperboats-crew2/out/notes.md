# Paperboats · Bumblebee · Crew 2

2,196 triangles in 1 closed shell, including both oars. One embedded 1024 × 1024 JPEG supplies the unlit base colour. The UVs cover 85.6% of the atlas with a minimum gap of 10 pixels.

The grip, finger creases and wing veins are painted. Close up, the forelock still looks angular in profile and the far hand can disappear behind the head.

## GLB comparison

Both files contain mesh `soft` and material `wax`. Both measure 0.885742 m high in the bind pose, including the blades below the origin.

All eight bones match in name, hierarchy, rest transform and inverse bind matrix. Both files use `low`, `body`, `head`, `wingL`, `wingR`, `shell`, `oarL`, `oarR`.

All nine sampled actions match, including every channel, timestamp and sample value. The table shows the earliest and latest keys and their difference in seconds.

| Action | Source range | Export range | Source length | Export length |
|---|---:|---:|---:|---:|
| cheer | 0.0417–1.0417 | 0.0417–1.0417 | 1.0000 | 1.0000 |
| cold | 0.0000–2.0417 | 0.0000–2.0417 | 2.0417 | 2.0417 |
| glanceL | 0.0417–1.2083 | 0.0417–1.2083 | 1.1667 | 1.1667 |
| glanceR | 0.0417–1.2083 | 0.0417–1.2083 | 1.1667 | 1.1667 |
| hit | 0.0000–1.0417 | 0.0000–1.0417 | 1.0417 | 1.0417 |
| left | 0.0000–1.0417 | 0.0000–1.0417 | 1.0417 | 1.0417 |
| right | 0.0000–1.0417 | 0.0000–1.0417 | 1.0417 | 1.0417 |
| row | 0.0417–1.2083 | 0.0417–1.2083 | 1.1667 | 1.1667 |
| wait | 0.0417–3.7917 | 0.0417–3.7917 | 3.7500 | 3.7500 |

The mesh uses up to two weights per vertex. A triangle intersection check found no crossings between nonadjacent faces in the bind pose, at the original keys or at 48 Hz between them.
