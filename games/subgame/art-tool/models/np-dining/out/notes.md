# Dining room and lift

One 1024 × 1024 JPEG, quality 99, embedded byte-for-byte in every file. Reused swatches have 12 pixels between their sampling bounds. Shells are counted after welding UV and normal splits. Dimensions are width × depth × height in metres.

| File | Triangles / limit | Shells | Size |
|---|---:|---:|---|
| np-dine | 356 / 400 | 1 | 1.199 × 1.199 × 0.760 |
| np-setting | 498 / 500 | 4 | 0.459 × 0.335 × 0.140 |
| np-diner | 448 / 450 | 1 | 0.460 × 0.523 × 0.900 |
| np-piano | 938 / 1100 | 2 | 1.500 × 0.649 × 1.250 |
| np-stool | 244 / 250 | 1 | 0.380 × 0.380 × 0.500 |
| np-side | 488 / 500 | 1 | 1.800 × 0.510 × 0.950 |
| np-candle | 236 / 250 | 1 | 0.130 × 0.130 × 0.380 |
| np-lift | 1108 / 1200 | 2 | 1.900 × 1.900 × 2.500 |
| np-gate | 492 / 500 | 1 | 1.500 × 0.060 × 2.200 |
| np-cart | 496 / 500 | 1 | 1.000 × 0.600 × 1.697 |
| np-linen | 496 / 500 | 1 | 1.200 × 0.450 × 1.900 |
| np-easel | 168 / 250 | 1 | 0.550 × 0.500 × 1.200 |
| np-door2 | 524 / 600 | 1 | 0.900 × 0.050 × 2.300 |
| np-entrance | 878 / 900 | 2 | 2.200 × 0.346 × 2.700 |

The gate scales from its lower left edge. The glazed leaf pivots on the left. The open piano lid rotates around local X. The entrance bolt slides along X. Only the lift shade uses `Edelweiss_shine`.

The painted keys and fork slots look flat at grazing angles. The goblet is opaque, and the towel stacks rely on painted folds. The chair and stool retain a few angular curves up close.

Rebuild with `node blender.mjs make.py`. The sheet uses unlit orthographic views scaled separately for readability.
