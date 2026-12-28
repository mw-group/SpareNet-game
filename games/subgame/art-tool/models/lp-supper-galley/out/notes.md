# Supper galley

All 13 files use the same embedded 1024 × 1024 sRGB JPEG, saved at quality 98. The base colour includes painted reflections and a baked occlusion pass. Repeated trims share UVs. Separate atlas tiles have 10 pixels of gutter, with five pixels of colour bleed per side.

The table compares the written GLBs to the supplied files. Each row gives the Blender object and mesh name, material slots in reference order, the local box in metres (Blender XYZ), and the largest absolute difference across its six limits. Each origin is the identity node at (0, 0, 0). Shells are counted after welding coincident positions across UV and normal splits.

| GLB | Object / mesh | Materials | Triangles / limit | Shells | Minimum XYZ | Maximum XYZ | Max error (mm) | Origin |
| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- |
| pot | hard / hard | solid | 964 / 970 | 1 | -0.4268, -0.3501, 0 | 0.4268, 0.3501, 0.2949 | 0.0000 | match |
| pan | hard / hard | solid | 532 / 550 | 1 | -0.3750, -0.5957, 0 | 0.4053, 0.3750, 0.1602 | 0.0000 | match |
| plate | hard / hard | solid | 560 / 600 | 1 | -0.3452, -0.3452, 0 | 0.3452, 0.3452, 0.0571 | 0.0000 | match |
| dirty | soft / soft | wax, solid | 878 / 990 | 1 | -0.3452, -0.3452, 0 | 0.3452, 0.3452, 0.0713 | 0.0000 | match |
| board | hard / hard | solid | 308 / 320 | 1 | -0.3799, -0.3101, 0 | 0.4058, 0.2700, 0.0923 | 0.0000 | match |
| rack | hard / hard | solid | 372 / 380 | 1 | -0.4102, -0.4102, 0 | 0.4102, 0.4102, 0.3501 | 0.0000 | match |
| sink | soft / soft | wax, solid | 714 / 720 | 1 | -0.4502, -0.4199, -0.0063 | 0.4502, 0.4199, 0.3896 | 0.0000 | match |
| bin | hard / hard | solid | 460 / 460 | 1 | -0.3799, -0.3799, -0.2012 | 0.3901, 0.4814, 0.3955 | 0.0000 | match |
| back | hard / hard | solid | 128 / 280 | 1 | -0.4248, -0.4199, 0 | 0.4248, 0.4248, 0.1699 | 0.0000 | match |
| crate | hard / hard | solid | 448 / 470 | 1 | -0.4902, -0.4751, -0.0049 | 0.4902, 0.4751, 0.1650 | 0.0000 | match |
| barrel | hard / hard | solid | 716 / 740 | 1 | -0.3545, -0.3599, 0.0200 | 0.3545, 0.3599, 0.7998 | 0.0000 | match |
| bollard | hard / hard | solid | 702 / 720 | 1 | -0.1948, -0.2002, 0 | 0.1948, 0.2002, 0.3999 | 0.0000 | match |
| buoy | hard / hard | solid | 880 / 920 | 1 | -0.3511, -0.0908, -0.3511 | 0.3511, 0.0908, 0.3511 | 0.0000 | match |

All names, primitive assignments, origins and boxes match. The dirty plate and sink use wax, retaining their unused solid slot. The barrel starts 20 mm above zero, the bin extends through deck level, and the buoy hangs about its centre, as in the originals. Blender Z up converts to glTF Y up. The mesh checks found no boundary edges, non-manifold edges, zero-area faces, edges shorter than 1 cm or intersections between non-adjacent triangles. A second test found no pairs of triangles without a shared vertex closer than 5 mm.

JPEG SHA-256
`7a751f2a3147ebd0348630a03e699eda02356fd23dce5e61239083e5d4e35f68`

## Art review

The skillet lip and brass rails look more angular in close side views than I would like. The crate handholds are painted recesses. Fine details such as the little compass on the plate soften at phone scale.
