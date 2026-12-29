# Offices and laboratory

All twelve files embed the same three 4096 × 4096 JPEGs at quality 95. Patina uses sRGB base color, tangent-space +Y normal, and linear occlusion, roughness and metallic in R, G and B. Each distinct atlas region has ten pixels of edge dilation on each side.

Shells count edge-connected surfaces before normal and UV splits. Dimensions are width × depth × height in metres.

| Model | Triangles / limit | Shells | Dimensions |
|---|---:|---:|---|
| desk | 3606 / 5600 | 1 | 1.600 × 0.800 × 0.760 |
| desk-down | 3606 / 5600 | 1 | 1.600 × 0.760 × 0.800 |
| cabinet | 2300 / 4000 | 1 | 0.500 × 0.600 × 1.350 |
| locker | 2626 / 4000 | 1 | 1.200 × 0.500 × 1.900 |
| computer | 6312 / 6400 | 2 | 1.800 × 0.800 × 1.900 |
| screen | 1988 / 2400 | 1 | 0.544 × 0.503 × 0.496 |
| bench-lab | 5524 / 7200 | 1 | 2.400 × 0.800 × 1.000 |
| fume | 4778 / 7200 | 1 | 1.500 × 0.800 × 2.200 |
| chair | 3908 / 4000 | 5 | 0.507 × 0.559 × 0.880 |
| board | 2102 / 2400 | 5 | 1.800 × 0.568 × 1.900 |
| plant-dead | 2312 / 2400 | 24 | 0.788 × 0.682 × 1.439 |
| extinguisher | 2380 / 2400 | 2 | 0.292 × 0.199 × 0.610 |

Minimum area-based density is 12.18 px/cm. All models are static like the supplied files. Cabinet depth includes the extended drawer.

## Close-up limitations

The wired glass is opaque and its interior has no parallax. Repeated panels share wear. The folded leaves have two visible sides and no solid thickness. The shared relief bake supplies normals and curvature. Selected panels also use contact and relief projected from the high meshes.
