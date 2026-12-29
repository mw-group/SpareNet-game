# Canyon Vault · Police lead

| Export | Triangles | Embedded maps | Connected shells |
| --- | ---: | --- | ---: |
| cv-cop-1.glb | 39,600 | Body and head each have three 4096 × 4096 maps | 4 |
| cv-cop-1-far.glb | 8,904 | One set of three 1024 × 1024 maps | 4 |

One skinned mesh named `body` runs from crown to boots. The raised shield, radio and lead are separate. The 40 bones, grip axes and two-second breathing loop match the archived rig. The helmet crown stands at 1.78 m and the shield reaches 1.82 m.

Each set contains base colour, tangent normal (+Y) and packed occlusion, roughness and metallic (RGB). JPEG quality is 95. The shield shares the head atlas, so head and distance base colour use PNG for alpha. Curvature drives edge wear in the colour and roughness maps.

The jaw has weights but the eyes are fixed. The inner glove and pouch gussets look softer than the face up close. Small fasteners and stitching rely on the surface maps. At 40 m the pale band reads more clearly than the transparent shield.

Rebuild with `node blender.mjs make.py` using the paintings in `refs/`.
