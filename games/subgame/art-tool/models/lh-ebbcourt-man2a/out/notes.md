# Low tide · man2a

5,600 triangles, 2,802 welded vertices, 1 connected closed shell and no loose parts. Height 1.737305 m from the soles. One 1024 × 1024 JPEG, quality 99, on `wax`. The 36 UV islands cover 88.9% of the image with 10 px minimum spacing. Lighting and occlusion are painted into Base Color.

The deepest bends and overhead reaches still pinch and overlap locally, especially at the armpits. Hands or forearms can clip the head during a few gestures. The toes are painted on a shared forefoot.

Rebuild with `node blender.mjs make.py` in the project folder. The sheet uses the exported GLB reimported into Blender with flat texture shading.

## File comparison

Read `refs/man2a.glb` and `lh-ebbcourt-man2a.glb` after export. Both have mesh **soft** and material **wax**. All 14 joint names, rest transforms, hierarchy and inverse bind matrices match.

hips, chest, head, tail, armL, foreL, handL, armR, foreR, handR, legL, shinL, legR, shinR

All 13 motion names and time spans match. The table gives first and last frames at 24 fps, including any frame-zero constant tracks. Durations use elapsed time between those endpoints. All original sample values were checked against the exported channels.

| Motion | Source frames | GLB frames | Source seconds | GLB seconds |
|---|---:|---:|---:|---:|
| block | 0–21 | 0–21 | 0.875000 | 0.875000 |
| cheer | 1–27 | 1–27 | 1.083333 | 1.083333 |
| clap | 0–31 | 0–31 | 1.291667 | 1.291667 |
| dive | 0–31 | 0–31 | 1.291667 | 1.291667 |
| glad | 0–39 | 0–39 | 1.625000 | 1.625000 |
| idle | 0–79 | 0–79 | 3.291667 | 3.291667 |
| pass | 0–19 | 0–19 | 0.791667 | 0.791667 |
| ready | 0–49 | 0–49 | 2.041667 | 2.041667 |
| run | 1–15 | 1–15 | 0.583333 | 0.583333 |
| sad | 0–45 | 0–45 | 1.875000 | 1.875000 |
| serve | 0–35 | 0–35 | 1.458333 | 1.458333 |
| set | 0–19 | 0–19 | 0.791667 | 0.791667 |
| spike | 1–27 | 1–27 | 1.083333 | 1.083333 |
