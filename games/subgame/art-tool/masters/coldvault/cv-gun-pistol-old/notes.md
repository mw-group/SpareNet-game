# Canyon Station · Old service pistol

| Model | Triangles | Mesh objects | Closed shells |
| --- | ---: | ---: | ---: |
| vm-pistol-old | 17,498 | 14 | 14 |
| w-pistol-old | 6,972 | 1 | 14 |

Each GLB embeds the same three 4096 × 4096 JPEGs at quality 95. They carry sRGB base colour, tangent-space +Y normals and linear occlusion, roughness and metallic in RGB order. Both meshes use the same atlas coordinates. The main side flats get 98–111 pixels/cm, with 19 px between charts. The receiver, grip frame and trigger guard form one continuous shell. The grip screws, chequering, checks in the wood and smaller pins are surface details.

I chose an overall length of 189.8 mm, height of 134 mm and width of about 33 mm. No previous pistol envelope was supplied. The world origin is in the grip. The view model retains the 49 reference joints and inverse binds. The arms appear only in the sheet. The built-in image tool rejected the concept prompt, so I drew the three views locally before modeling. The tool supplied the steel, walnut and canyon images.

## Actions

Times are seconds at 30 fps. The frame after the slash is zero-based. Out is the first frame with the magazine clear. In marks the seated floorplate. Ready marks the return to the destination pose. The two reloads share one magazine mesh, exchanged out of view. The empty reload locks the slide back and releases it at frame 58.

| Clip | Length | Loop | Out | In | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.00 | Yes | — | — | — |
| run | 0.60 | Yes | — | — | — |
| draw | 0.70 | No | — | — | 0.70 / 21 |
| away | 0.40 | No | — | — | — |
| fire | 0.467 | No | — | — | 0.467 / 14 |
| aim-in | 0.20 | No | — | — | 0.20 / 6 |
| aim-idle | 2.00 | Yes | — | — | — |
| aim-fire | 0.467 | No | — | — | 0.467 / 14 |
| reload | 2.30 | No | 0.633 / 19 | 1.633 / 49 | 2.30 / 69 |
| reload-empty | 2.70 | No | 0.633 / 19 | 1.633 / 49 | 2.70 / 81 |
| look | 3.00 | No | — | — | 3.00 / 90 |

## Remaining compromises

The glove padding can overlap at the support fingertips. The world model loses some roundness on the hammer and around the milled recesses at inspection distance. The magazine top and chamber are simplified. Closed assemblies retain internal contact faces. I did not verify 1 mm clearance between every pair of surfaces during motion.

## Rebuild

Run `node blender.mjs make.py` from the project directory. Source images and the local three-view concept are in `sources/`. The high and game meshes are built in millimetres in Blender and exported in metres. The build uses the local C++ compiler for the high-to-low ray bake and the installed Python 3 with NumPy and Pillow for packing and presentation.
