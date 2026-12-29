# Station machinery

All eleven files embed byte-identical 4096 × 4096 JPEGs at quality 95 for base colour, tangent-space normal (+Y), and occlusion / roughness / metallic (RGB). One shared Foundry material. Separate trim regions have 24 pixels of padding between them. Repeated parts share UV space.

| Model | Triangles | Limit | Shells | Size in metres (X × depth × height) |
| --- | ---: | ---: | ---: | --- |
| turbine | 18176 | 20800 | 1 | 5 × 2.626 × 2.4 |
| pump | 6746 | 8800 | 1 | 1.8 × 0.9 × 1.1 |
| tank | 5556 | 5600 | 1 | 1.6 × 1.652 × 2.998 |
| pipe-straight | 1216 | 1280 | 1 | 3 × 0.6 × 0.6 |
| pipe-bend | 2368 | 2400 | 1 | 1.05 × 1.05 × 0.6 |
| pipe-valve | 4022 | 5600 | 1 | 1.5 × 0.93 × 1.019 |
| ducts | 2000 | 3200 | 1 | 3 × 0.6 × 0.6 |
| switchgear | 4964 | 5600 | 1 | 2.4 × 0.604 × 2 |
| desk-control | 7086 | 8800 | 1 | 2.6 × 0.9 × 1.1 |
| cable-drum | 3504 | 4000 | 1 | 1.2 × 0.8 × 1.2 |
| crane | 15782 | 17600 | 2 | 8.19 × 1.81 × 7.5 |

Shell counts are by connected surface per object after welding UV and normal splits. The crane has a separate `hook` node. Its jib extends 7 m from the mast pivot, plus a 1.19 m counterarm.

The 0.50 m pipes have 0.60 m flanges. Their centres are 0.30 m above the floor. The bend has a 0.75 m centreline radius. The valve origin follows the pipe, under its spindle. Ground-contact faces are open.

## Limitations

Paint wear repeats along the castings and several gauges share needle positions. Normal and curvature detail comes from shared reliefs. The drum and control panels also have contact shade projected from the high meshes. Other surfaces rely on the shared shading, so some seams are visible up close.
