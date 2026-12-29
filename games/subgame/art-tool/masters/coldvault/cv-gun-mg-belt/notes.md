# MG-Belt

| File | Triangles | Mesh objects | Closed shells¹ | Rig |
| --- | ---: | ---: | ---: | --- |
| vm-mg-belt.glb | 33,752 | 20 | 103 | 49 shared bones |
| w-mg-belt.glb | 6,992 | 1 | 74 | None |

¹ Connected surfaces after welding identical positions within each mesh. The receiver is a single shell. The two files embed the same three 4096 × 4096 JPEGs at quality 95, with 4:4:4 chroma sampling. They contain sRGB base colour, tangent-space +Y normals, and linear occlusion, roughness and metallic in R, G and B. The world model measures 0.993 m long, 0.153 m wide and 0.286 m high. The grip defines its origin.

## Action timing

Times are in seconds from frame zero at 30 fps. Ready indicates when the action has settled into its firing pose. Both reloads remove the box at frame 40 and seat it at frame 67. The replacement uses the same mesh below the frame.

| Action | Length | Loop | Box out | Box in | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.000 | Yes | — | — | 0.000 |
| run | 0.600 | Yes | — | — | 0.600 |
| draw | 0.700 | No | — | — | 0.700 |
| away | 0.400 | No | — | — | — |
| fire | 0.500 | No | — | — | 0.500 |
| aim-in | 0.200 | No | — | — | 0.200 |
| aim-idle | 2.000 | Yes | — | — | 0.000 |
| aim-fire | 0.567 | No | — | — | 0.567 |
| reload | 4.000 | No | 1.333 | 2.233 | 4.000 |
| reload-empty | 4.000 | No | 1.333 | 2.233 | 4.000 |
| look | 3.000 | No | — | — | 3.000 |

The cover uses `hammer` and lifts from frame 11 to 23. It closes on frame 89. The empty reload pulls the charging handle back from frame 99 to 105 and releases it by frame 109. `lever` moves the handle and `slide` moves the bolt. Each group of four rounds follows one of `part1` and `part2`. The police arms are preview-only.

## Review

The two rigid belt sections make a sharper bend than I would like during the exchange. Finger contact is approximate on the fast transitions. The world model softens the sight drums and uses a smooth handle. Some closed fittings extend into their seats and retain hidden contact faces. The 60 px/cm target is concentrated on the sight, cover, feed and receiver faces nearest the eye. Density falls on bevels and distant parts.

The original concept was drawn locally after the image tool declined the turnaround. The built-in tool supplied the material studies and the courtyard background. The sheet shows renders of the exported geometry.
