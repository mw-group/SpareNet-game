# Blotter desk set

All 13 exports passed. 7,278 triangles in total. Each file embeds the same 1024 × 1024 RGB JPEG at quality 97 with 4:4:4 sampling. The atlas has 12 px between distinct regions. Repeated parts reuse paint.

## Reference comparison

The build read back each GLB and checked its node names, mesh names, materials, assignments and origin against the reference. Size is in Blender X × Y × Z metres. The error column gives the largest difference across the minimum and maximum coordinates of every corresponding mesh, including the lamp bulb.

| File | Triangles / limit | Shells | Object and mesh → material | Size in m | Max box error in m | Origin |
|---|---:|---:|---|---|---:|---|
| button | 240 / 250 | 1 | `hard` → `solid` | 4.680 × 4.800 × 0.900 | 0.000000 | Match |
| clip | 260 / 280 | 1 | `hard` → `solid` | 2.720 × 7.820 × 0.451 | 0.000000 | Match |
| coins | 1428 / 1460 | 3 | `hard` → `solid` | 8.282 × 6.998 × 2.580 | 0.000000 | Match |
| cookie | 778 / 890 | 1 | `soft` → `wax` | 10.839 × 10.836 × 2.479 | 0.000000 | Match |
| die | 588 / 700 | 1 | `hard` → `solid` | 3.120 × 3.120 × 3.060 | 0.000000 | Match |
| die2 | 588 / 700 | 1 | `hard` → `solid` | 3.120 × 3.120 × 3.060 | 0.000000 | Match |
| marble | 176 / 180 | 1 | `hard-light` → `lit_shine` | 3.000 × 3.000 × 3.000 | 0.000000 | Match |
| marble2 | 176 / 180 | 1 | `hard-light` → `lit_shine` | 3.000 × 3.000 × 3.000 | 0.000000 | Match |
| pin | 218 / 230 | 1 | `hard` → `solid` | 2.276 × 2.521 × 5.253 | 0.000000 | Match |
| mug | 588 / 590 | 1 | `hard` → `solid` | 14.993 × 11.400 × 12.400 | 0.000000 | Match |
| plant | 818 / 820 | 1 | `hard` → `solid` | 17.778 × 15.771 × 24.325 | 0.000000 | Match |
| clock | 784 / 790 | 1 | `hard` → `solid` | 12.800 × 4.703 × 17.096 | 0.000000 | Match |
| lamp | 636 / 640 | 2 | `hard` → `solid`<br>`hard-light` → `lit_shine` | 17.400 × 24.622 × 39.639 | 0.000000 | Match |

All nodes use identity transforms. The original offsets from the desk are intentional. The cookie retains the unused `solid` slot. The dice share one geometry and the marbles share another, with different atlas coordinates for each colour.

Shells are counted per mesh after joining identical positions across UV seams. Each coin stack shares edges at the contact between coins. The two lamp meshes meet along the same ten edges. The assembled meshes passed the edge, intersection and 4 cm clearance checks.

## Art review

I opened up the spacing between the three piles of coins to clear the overlaps in the reference. The marble outlines still show facets close up, and the thin edge of the clip loses contrast at long range.

Atlas SHA-256  
`9be8e8097b161b08d94295d2dac052219e44c64a4ea42d0efe1aa7008865411b`

Run `node blender.mjs make.py` in the project folder to rebuild the models, review renders, sheet and report.
