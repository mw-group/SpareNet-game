# The Listener

2,598 triangles · 1 connected shell · 0 loose pieces · 1 embedded 1024 × 1024 JPEG

The mesh, UVs, normals, weights, bind matrices and JPEG match the source bytes. Nodes, rest transforms and material are unchanged. Six new clips, 30 fps, linear translation and quaternion keys for all 16 bones. The half frame in `hurt` keeps its exact 0.45 s duration.

## Playback checks

Decoded the GLB at every frame, every key and quarter frames, with extra samples through the swing. Slip is the maximum 3D displacement of any planted sole vertex. No steps or game travel. Floor depth is the deepest vertex below zero. Bend angles start at full extension.

| Clip | Seconds | Samples | Slip mm | Depth mm | Elbow | Knee | Wrist max |
|---|---:|---:|---:|---:|---:|---:|---:|
| knock | 3.10 | 418 | 0.153 | 0.100 | 29.0–131.5° | 116.9–120.9° | 75.9° |
| hurt | 0.45 | 55 | <0.001 | <0.001 | 74.0–125.5° | 116.9–117.6° | 43.4° |
| open | 2.20 | 265 | 0.009 | 0.041 | 39.1–125.5° | 116.9–120.4° | 84.7° |
| killed | 1.60 | 193 | <0.001 | 1.316 | 27.7–133.4° | 120.4–121.2° | 85.1° |
| rise | 1.00 | 121 | 0.008 | <0.001 | 113.3–137.2° | 116.9–120.4° | 46.5° |
| die | 3.60 | 433 | 0.013 | 0.011 | 79.4–125.5° | 116.9–125.2° | 41.4° |

- Across 1,485 poses, 0 nonadjacent triangle intersections, including limb against trunk. No elbow or knee flips. The largest change of elbow or knee plane between samples was 12.3°. Root travel and rigid slab drift were zero.
- `knock` and `hurt` close exactly. All joins with the first pose of `listens`, and both joins in `open` → `killed` → `rise`, match in every channel. Endpoint speed is 0 mm/s. The finger visits the lips before returning to the lower starting pose. `die` stays down from 2.80 s.
- `knock` is the only outgoing blow. The knob centre reaches 2.162 m high and moves <0.001 mm during 0.60–1.32 s. Peak speed into **frame 42 (1.40 s)** is 50.9 m/s over the last full frame and 69.5 m/s over the final key interval. HIT runs through 1.50 s. The pad lands 0.600 m ahead of the sole, measured between contact centres. Knob drift through 2.30 s is 0.105 mm.
- The ear moves 96 mm out from the plate (108 mm maximum rim travel) in `hurt`. In `die` the wrist moves <0.001 mm relative to the ear at frame samples from 1.20 s onward. In `rise` the ear reaches the plate on frame 17.
- `killed` is the response to the player's sword. A frontal thrust from 1.1 m has a clear path to the breast from 0.60 to 1.05 s. The sword belongs to the player.

## Art review

I reviewed 12 moments per action from the front, the side and above the player in three passes. At 6 m the raised arm clears both edges of the slab in silhouette. The hand is still dark against the iron at the end of `killed`, especially at phone size.
