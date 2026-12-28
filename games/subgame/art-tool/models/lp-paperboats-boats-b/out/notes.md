# Paperboats · Pond racers

Each exported GLB was read back and compared with its namesake in `refs/`. Mesh object, mesh data and material names match on all six. The table gives width, length and height in metres, the base elevation, then the largest difference between corresponding box limits and the origin offset, both in millimetres.

| File | Triangles | Shells | Object / mesh / material | W × L × H (m) | Base (m) | Box Δ (mm) | Origin Δ (mm) |
|---|---:|---:|---|---|---:|---:|---:|
| boat2-0 | 1,826 | 1 | hard / hard / solid | 1.07129 × 2.79785 × 1.90088 | -0.01074 | 0 | 0 |
| boat2-1 | 2,010 | 1 | hard / hard / solid | 1.07129 × 2.79785 × 1.81152 | -0.01172 | 0 | 0 |
| boat2-2 | 2,234 | 1 | hard / hard / solid | 1.07031 × 2.79785 × 1.72217 | -0.01221 | 0 | 0 |
| boat3-0 | 1,826 | 1 | hard / hard / solid | 1.07129 × 2.79785 × 1.90088 | -0.01074 | 0 | 0 |
| boat3-1 | 2,010 | 1 | hard / hard / solid | 1.07129 × 2.79785 × 1.81152 | -0.01172 | 0 | 0 |
| boat3-2 | 2,234 | 1 | hard / hard / solid | 1.07031 × 2.79785 × 1.72217 | -0.01221 | 0 | 0 |

All have identity transforms at (0, 0, 0). The bows face Blender −Y and the pennants stream aft. GLB uses +Y up. Each mesh is one closed, consistently wound shell after welding UV and normal splits by position. No self-intersections were found. The shortest edge measures 10.41 mm.

## Shared artwork

One embedded 1024 × 1024 JPEG at quality 98, identical byte for byte in every file. The two inks occupy adjacent columns. Rows carry the three stages of water damage. Mirrored panels reuse their artwork. Atlas coverage measures 73.9% with at least 10.5 px between distinct islands. All shading is in Base Color.

SHA-256 `2436ea9ebec780b85dae16eda5d29f4bc97ebb380b9e1f76d837d823d9e966b5`

## Art review

The smallest droplets and paper fibres disappear at the far end of the race camera. The torn silhouettes and cool waterlines carry the damage cue there. The two hull sides share the same flower print, so their speckling repeats.

Rebuild from the project root with `node blender.mjs make.py`. The unlit sheet uses the reimported GLBs.
