# The Measurer

| File | Triangles | Connected shells |
| --- | ---: | ---: |
| sw-measurer.glb | 3,386 | 6 |
| sw-rope.glb | 120 | 1 |

Both embed identical 1024 × 1024 JPEG base color data. Counts weld UV splits. The continuous body uses 2,534 triangles. The coil mesh uses 732 for the hank, two shoulder ties and the working span. The fixed line uses 120.

Use the first frame of `talk` for the encounter. The standing bind pose is the hero's. The clips set her height and crouch. The left sole adds 30 mm. The line joins the next piece at (0, 0.02, 0.9) facing +Z.

The finger groups and lip movement are subtle. The lifted span stretches between the grips and separates from the fixed line during `pull`. I would like a more natural bend as she lifts it. No same-name reference models were supplied to check the 5% envelope.

Rebuild with `node blender.mjs make.py`. Add `-- final action audit proof reimport` for the full review.
