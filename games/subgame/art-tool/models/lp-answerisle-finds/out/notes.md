# Tidepool  /  Island finds

The comparison uses the positions, indices, UVs, names and node transforms read back from the exported GLBs and the corresponding files in `refs/`. Each row gives the **common** reference and export bounds in metres, in glTF X, Y, Z order with Y up. Shell counts join vertices split only by UVs.

| File | Triangles / limit | Shells | Mesh object · material | Min | Max | Max Δ (mm) | Origin |
|---|---:|---:|---|---|---|---:|---|
| d-clam | 264 / 270 | 2 | hard · solid | -0.3018 0.0200 -0.1401 | 0.3213 0.2002 0.2251 | 0.000 | Same |
| d-crab | 440 / 440 | 1 | hard · solid | -0.4243 -0.0088 -0.1802 | 0.4243 0.2900 0.4302 | 0.000 | Same |
| d-curio | 220 / 220 | 1 | hard · solid | -0.1094 0.0107 -0.2852 | 0.2588 0.3101 0.3608 | 0.000 | Same |
| d-glass | 216 / 230 | 3 | hard-light · lit_shine | -0.2778 0.0068 -0.2812 | 0.2554 0.1934 0.2012 | 0.000 | Same |
| d-kelp | 336 / 340 | 1 | hard · solid | -0.4072 -0.0410 -0.3784 | 0.4072 0.2075 0.4175 | 0.000 | Same |
| d-rope | 686 / 700 | 1 | hard · solid | -0.3120 0.0059 -0.3198 | 0.5918 0.3018 0.3198 | 0.000 | Same |
| d-stone | 216 / 230 | 3 | hard · solid | -0.4087 -0.0273 -0.3296 | 0.3618 0.3101 0.2725 | 0.000 | Same |
| d-wood | 224 / 230 | 3 | hard · solid | -0.5547 0.0229 -0.3315 | 0.5547 0.2739 0.4341 | 0.000 | Same |
| pebble | 216 / 230 | 3 | hard · solid | -0.1636 -0.0259 -0.0898 | 0.2969 0.1035 0.2397 | 0.000 | Same |
| rock | 216 / 230 | 3 | hard · solid | -0.7739 -0.3169 -0.5107 | 0.8813 0.7007 0.5425 | 0.000 | Same |
| stump | 256 / 260 | 3 | hard · solid | -1.4502 -0.0298 -0.5498 | 1.4502 1.1064 0.9575 | 0.000 | Same |
| mud0 | 988 / 1020 | 1 | hard · solid | -0.5962 -0.7705 -0.6016 | 0.6104 0.4565 0.7666 | 0.000 | Same |
| mud1 | 988 / 1020 | 1 | hard · solid | -0.6807 -0.0537 -0.6899 | 0.6807 1.1323 0.7666 | 0.000 | Same |
| rod | 120 / 130 | 1 | hard · solid | -0.0303 -0.2500 -0.0352 | 0.0303 1.9004 0.0601 | 0.000 | Same |
| can | 238 / 240 | 1 | hard · solid | -0.1235 0.0000 -0.1401 | 0.1235 0.3540 0.3354 | 0.000 | Same |
| oranges | 450 / 460 | 5 | hard · solid | -0.5083 0.7998 0.2466 | 0.6084 1.6001 0.7100 | 0.000 | Same |

All 16 mesh and material names match. Nodes retain the original identity transform, including the elevated oranges and the underground part of mud0. Both mud states use the same generator. The one-piece can includes a handle loop and a shallow recessed mouth.

6,074 triangles in total. Closed oriented shells, no detected self-intersections or UV overlaps. The minimum measured gap between UV island bounds is 12.0 px.

Every file embeds the same 1024 × 1024 RGB JPEG at quality 98. The unlit base colour includes the painted details, ambient occlusion and highlights. Each allocated UV rectangle has 6 px of bleed on all sides.

Shared JPEG SHA-256  `7318bc94b60abec9d838c6f7745e96eafeb439d548aa0d8ddae067891711ef78`

## Close-up limits

The glass reflections are fixed in the paint. The small claws and leaf tips look angular up close, and the rod bindings become hard to see at the far end of the game view.

Rebuild with `node blender.mjs make.py`. Use `node blender.mjs make.py review` for extra camera angles.
