# Station machinery

All eleven GLBs embed the same 1024 × 1024 JPEG in one unlit base-colour material. The atlas has five pixels of bleed per edge. Repeated surfaces share UV space.

| Model | Triangles | Limit | Shells | Size in metres (X × depth × height) |
| --- | ---: | ---: | ---: | --- |
| turbine | 2578 | 2600 | 1 | 5 × 2.6 × 2.4 |
| pump | 948 | 1100 | 1 | 1.8 × 0.9 × 1.1 |
| tank | 668 | 700 | 1 | 1.6 × 1.636 × 3 |
| pipe-straight | 156 | 160 | 1 | 3 × 0.571 × 0.6 |
| pipe-bend | 276 | 300 | 1 | 1.035 × 1.035 × 0.6 |
| pipe-valve | 664 | 700 | 1 | 1.5 × 0.927 × 1.019 |
| ducts | 348 | 400 | 1 | 3 × 0.6 × 0.6 |
| switchgear | 548 | 700 | 1 | 2.4 × 0.6 × 2 |
| desk-control | 602 | 1100 | 1 | 2.6 × 0.9 × 1.1 |
| cable-drum | 480 | 500 | 1 | 1.2 × 0.8 × 1.2 |
| crane | 2198 | 2200 | 2 | 8.19 × 1.81 × 7.5 |

Shell counts are by connected surface per object after welding UV and normal splits. The crane has a separate `hook` node. Its jib extends 7 m from the mast pivot, plus a 1.19 m counterarm.

The 0.50 m pipes have 0.60 m flanges. Their centres are 0.30 m above the floor. The bend has a 0.75 m centreline radius. The valve origin follows the pipe, under its spindle. Ground-contact faces are open.

## Limitations

The paint repeats on long runs and the cabinet gauges share needle positions. Some broad faces still fall below 5 pixels/cm, especially the turbine end plates, timber cheeks and crane. The dark pipe and duct mouths simulate depth.
