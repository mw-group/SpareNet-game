# Paperboats  /  Garden pond

One 1024 × 1024 JPEG at quality 98. All eight embedded copies are byte-identical. The atlas reserves 12 px between distinct painted regions. Repeated motifs reuse UVs.

| File | Triangles / limit | Shells | glTF size in m (X × Y × Z) | Max box error | Object and material | Origin |
|---|---:|---:|---|---:|---|---|
| pad.glb | 848 / 1020 | 3 | 2.0181 × 0.1196 × 2.0498 | 0.000000 m | `hard` → `solid`<br>`hard-light` → `lit_shine` | Match |
| padFlower.glb | 1184 / 1210 | 21 | 0.9556 × 0.5054 × 0.9810 | 0.000000 m | `soft` → `wax` | Match |
| pebbles.glb | 536 / 540 | 4 | 2.3179 × 1.0908 × 1.6787 | 0.000000 m | `soft` → `wax` | Match |
| rock.glb | 1080 / 1110 | 4 | 2.4004 × 1.9102 × 2.4004 | 0.000000 m | `soft` → `wax`<br>`hard-light` → `lit_shine` | Match |
| lantern.glb | 1106 / 1110 | 1 | 1.4014 × 3.8916 × 1.1680 | 0.000000 m | `hard` → `solid`<br>`hard-light` → `lit_shine` | Match |
| goal.glb | 2864 / 2930 | 32 | 14.5996 × 5.6211 × 1.0054 | 0.000000 m | `soft` → `wax`<br>`hard-light` → `lit_shine` | Match |
| cap.glb | 672 / 680 | 1 | 1.6675 × 0.9404 × 1.5918 | 0.000000 m | `hard` → `solid` | Match |
| dream.glb | 640 / 660 | 6 | 0.9941 × 0.9346 × 0.4614 | 0.000000 m | `soft` → `all_shine.001`<br>`hard` → `all_shine` | Match |

All eight comparisons passed. Mesh and node names, assignments, full material lists and identity transforms match the references. Box error includes both corners of every object. The unused `solid` slot is preserved where present.

Shells count connected surfaces after welding equal positions across UV and object boundaries. The lantern spans two objects. The flower has 20 separate petals. The gate includes 16 cloth flags and 12 leaves. All shells are closed, with no detected intersections or same-facing nonadjacent faces within 5 mm.

## Art review

The smallest pebble edges and the side of the thought bubble still show facets up close. At 20 m the little boat emblems on the flags read as coloured dots.

## Rebuild

Run `node blender.mjs make.py` here. Add `-- proof` for the extra unlit turnarounds in `tmp/turns.png`.

JPEG SHA-256  `f8563266059f17945e8c79cb4899a51a1bde63ec80c72bbf06715a1ef8d74df8`
