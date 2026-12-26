# The letter writer

3,498 triangles in 24 connected shells before UV splits. The body has 3,326 triangles in 17 shells, the desk has 104 in six, and the brush has 68 in one. The face, ears, neck, robe, arms, hands, legs and sandals still share one surface.

One embedded 1024 × 1024 JPEG supplies the unlit base colour. UV coverage is 76.4% with a 10 px minimum gap. The 32-joint skin uses at most three weights per vertex. The bind matrices and all four motions match the accepted file. Foot and seat drift stayed below 0.22 mm at 60 Hz.

Start in `stay`. In the shared standing bind pose the feet intersect the fixed box. The inner cuffs can still fold through themselves during `read`, and the handoff starts with the sheet under her thumb.

Rebuild with `node blender.mjs make.py`. Run the export checks with `node blender.mjs make.py -- test`.
