# Dropfields and Pillar

All six files use one embedded 1024 × 1024 JPEG apiece, with unlit material `set` and mesh `hard`. Shells count connected positions after welding UV and normal splits. Light is the sampled front projection on a 0–255 scale.

| File | Triangles | Shells | JPEG | Light |
| --- | ---: | ---: | --- | ---: |
| sw-heap-b.glb | 140 | 1 | drop.jpg | 112.5 |
| sw-heap-b-far.glb | 24 | 1 | drop.jpg | 114.5 |
| sw-chairs.glb | 188 | 4 | drop.jpg | 77.8 |
| sw-chairs-far.glb | 96 | 4 | drop.jpg | 78.7 |
| sw-parapet.glb | 90 | 1 | shaft.jpg | 130.5 |
| sw-parapet-far.glb | 24 | 1 | shaft.jpg | 131.3 |

The reference heap measures 114.5. Both new heaps match its four open edges exactly. Minimum near/far silhouette overlap over a 5° orthographic grid was 88.5% for the heap and 92.2% for the parapet. This measures projected geometry without backface culling.

## Remaining compromises

The far parapet uses two-sided folds with corner welds and edge contacts. Its posts and rail are open on their hidden sides. The far heap loses the turned leg and simplifies the pillow. The clock can still reveal repetition. The chair feet taper noticeably in profile. The supplied near chairs retain their original UV stretch. All five new meshes stay below 1.5×.

## SHA-256

Each embedded JPEG was extracted and compared byte for byte with the source listed above. The last hash covers the entire unchanged chair file.

- `drop.jpg`  `3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b`
- `shaft.jpg`  `2f8c481a012239e89f0e4453152889262af59b539a10776d6257548ea759ecd5`
- `sw-chairs.glb`  `6ea9285c532e6ac8877c516900af388ff614e171fbbe58345705fa1468cfb6a9`
