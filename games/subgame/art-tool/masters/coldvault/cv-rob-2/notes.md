# Safe expert

| Asset | Triangles | Loose shells before UV splits | Embedded textures |
| --- | ---: | ---: | --- |
| cv-rob-2.glb | 37,271 | 203 | body and head, 4096 × 4096 each |
| cv-rob-2-far.glb | 8,839 | 104 | one 1024 × 1024 atlas |

The figure stands 1.780 m tall. Each set has JPEG 95 base color, tangent +Y normal, and RGB occlusion, roughness and metalness. The sheet shows soft light, color alone, then run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order. The rifle is a temporary fit prop.

The sculpt uses a continuous control mesh with a subdivided detail pass. I transferred normals, occlusion and curvature to the game mesh and trimmed concealed faces.

**Rig comparison** — The checker read both exported binaries and refs/cv-moves.glb. Both skins match all 40 joint names in order and the inverse bind matrices exactly. All 42 action names and durations match the reference, with a maximum duration difference of 0.000 seconds. Channel targets, interpolation, key times and values also match. The far file has no actions.

**Limits** — The curls are thick at close range. The eyes use the sculpted facial surface and painted irises. A vertex check of the waist folds, cuffs, bands, pockets, mask and pouches found no penetration above 20 mm at three sampled times per action. The sampling cannot certify every frame, hidden face or 4 mm gap.

To rebuild from the saved paintings and references, run `node blender.mjs make.py`.
