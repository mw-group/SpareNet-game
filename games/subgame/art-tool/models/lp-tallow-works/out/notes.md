# Tallow · Chandler’s Works

The seven GLBs use the same embedded **1024 × 1024 JPEG** (575,914 bytes, byte-for-byte match). All materials use that one unlit base colour. The set covers about 83% of the atlas in UV space. Repeated parts share their painted regions. Separate regions have 10 px gutters.

## Geometry and names

All 13,920 triangles are counted from the exported indices. Every object, mesh and material name below matches its reference assignment. Shells are connected components after welding coincident positions across UV and normal splits. The first count joins the whole prop. The next counts keep the named objects separate in the order shown.

| File | Triangles / limit | Shells | By object | Object / mesh / material |
|---|---:|---:|---|---|
| p-boiler | 3,566 / 3,650 | 1 | 1 + 6 | `hard` / `hard` / `solid`<br>`hard-light` / `hard.001` / `lit_shine` |
| p-press | 1,668 / 1,720 | 1 | 1 + 2 | `hard` / `hard` / `solid`<br>`hard-light` / `hard.001` / `lit_shine` |
| p-stove | 1,626 / 1,780 | 1 | 1 + 2 | `hard` / `hard` / `solid`<br>`hard-light` / `hard.001` / `lit_shine` |
| p-vat | 1,534 / 1,600 | 1 | 1 + 1 + 1 | `soft` / `soft` / `wax`<br>`hard` / `hard` / `solid`<br>`hard-light` / `hard.001` / `lit_shine` |
| p-cabin | 1,832 / 1,870 | 1 | 1 + 8 | `hard` / `hard` / `solid`<br>`hard-light` / `hard.001` / `lit_shine` |
| p-shelf | 2,768 / 2,890 | 1 | 1 | `hard` / `hard` / `solid` |
| p-counter | 926 / 990 | 1 | 1 | `hard` / `hard` / `solid` |

Every joined surface has two oppositely wound faces at each edge. The shortest edge is 11.43 mm. The 5 mm proximity test found no disjoint, similarly oriented triangles with a normal dot product above 0.85.

## Placement

Bounds run from minimum to maximum in Blender X, Y, Z metres. The largest absolute change to any bound is shown in millimetres. All reference and output nodes have identity transforms at (0, 0, 0). The front faces −Y in Blender, exported as +Z with +Y up.

| File | Reference box | Exported box | Max change | Origin |
|---|---|---|---:|---|
| p-boiler | (-1.0250, -0.9620, 0.0000) → (0.9620, 0.9620, 3.4000) | (-1.0250, -0.9620, 0.0000) → (0.9620, 0.9620, 3.4000) | 0.000 mm | match |
| p-press | (-0.8800, -0.7500, 0.0000) → (1.0000, 0.7500, 2.4300) | (-0.8800, -0.7500, 0.0000) → (1.0000, 0.7500, 2.4300) | 0.000 mm | match |
| p-stove | (-0.8600, -0.7980, 0.0000) → (0.8600, 0.7980, 3.4000) | (-0.8600, -0.7980, 0.0000) → (0.8600, 0.7980, 3.4000) | 0.000 mm | match |
| p-vat | (-1.0827, -1.0874, 0.0000) → (1.0846, 1.0892, 1.4686) | (-1.0827, -1.0874, 0.0000) → (1.0846, 1.0892, 1.4686) | 0.000 mm | match |
| p-cabin | (-1.0100, -1.0200, 0.0000) → (1.0100, 1.0200, 3.1300) | (-1.0100, -1.0200, 0.0000) → (1.0100, 1.0200, 3.1300) | 0.000 mm | match |
| p-shelf | (-1.0000, -0.4000, 0.0000) → (1.0000, 0.4000, 2.4600) | (-1.0000, -0.4000, 0.0000) → (1.0000, 0.4000, 2.4600) | 0.000 mm | match |
| p-counter | (-1.0000, -0.6500, 0.0000) → (1.0000, 0.6500, 1.0950) | (-1.0000, -0.6500, 0.0000) → (1.0000, 0.6500, 1.0950) | 0.000 mm | match |

## Finish

I’d like more variation in the book covers and smoother tips on the longest wax drops. The repeated tooling and faceted wax are most visible at arm’s length.
