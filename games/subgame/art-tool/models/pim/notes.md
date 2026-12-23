# Pim

3,500 triangles at 1.28 m. One mesh and one material, both named `body`. Four closed shells before UV splits. The figure is continuous from shoes to hair, with one bird in the hair and two in the pocket.

The GLB is 440,752 bytes. Its single 1024 × 1024 base colour JPEG is 237,597 bytes. UV islands have 10 pixels of clearance. Lighting and wear are baked in.

All 18 bones and original animation samples match `refs/pim.glb`. Idle runs 4.00 s, talk 2.75 s and wave 1.25 s.

The grin stays fixed during talk. The fingers and the backs of the curls still look angular up close, and the pocket birds read best from behind.

Rebuild with `node blender.mjs make.py`. The built-in image tool made `pim-concept.png` from `concept-prompt.txt`. The bake uses its face and paper bird.
