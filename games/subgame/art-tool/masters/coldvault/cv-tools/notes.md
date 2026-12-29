# Canyon Station · Vault equipment

| Asset | Triangles | Loose shells | Width × length × height (mm) |
|---|---:|---:|---:|
| vm-drill | 16,880 | 95 | 222 × 526 × 253 |
| w-drill | 6,796 | 95 | 221 × 526 × 253 |
| vm-cutter | 8,677 | 44 | 166 × 453 × 184 |
| w-cutter | 6,865 | 44 | 166 × 453 × 185 |

Shell counts join matching positions across UV and shading seams. Each file embeds the same three 4096 × 4096 JPEGs at quality 95, with sRGB base color, +Y tangent normal and linear occlusion / roughness / metallic in RGB.

The two view models use the reference bind pose and 49 joint names. All six clips are baked at 60 fps. Arms appear only in the sheet. The second scene in `w-drill.glb` exposes `drill-on`, an upright instance of the same mesh with the magnetic face flush to the door at glTF Z = 0.

## Limitations

No earlier tool meshes were supplied for a size comparison. I sized the tools to the gloved grips. The world reel loses some roundness at close range. The drill hides part of the left glove, and the cutter tips are hard to see straight down the shaft. Buried faces were culled by visibility sampling, which can miss small patches at moving joints.

Rebuild offline with `node blender.mjs make.py` from the project root. Keep `art/` and `refs/` as source inputs.
