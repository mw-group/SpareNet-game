# Weighing Gate · III

All 28 GLBs embed the same 1024 × 1024 JPEG. The bottom right holds the distance trims. The single material is `set`, with unlit base colour. Each mesh is `hard`.

The two counts in each column are near / far. Shells count connected surfaces after welding coincident positions. Brightness is area-weighted sRGB luma.

| Module | Triangles | Shells | Brightness |
|---|---:|---:|---:|
| sw-wall-mid-a | 34 / 6 | 2 / 2 | 145.5 / 145.6 |
| sw-wall-mid-b | 40 / 6 | 2 / 2 | 145.6 / 145.6 |
| sw-wall-top | 78 / 10 | 1 / 1 | 147.1 / 147.1 |
| sw-low | 38 / 8 | 1 / 1 | 147.2 / 147.3 |
| sw-cliff | 66 / 8 | 1 / 1 | 149.7 / 149.9 |
| sw-cliff-b | 44 / 8 | 1 / 1 | 151.6 / 149.8 |
| sw-cliff-top | 84 / 10 | 1 / 1 | 150.8 / 150.9 |
| sw-cliff-corner | 72 / 8 | 1 / 1 | 149.8 / 150.1 |
| sw-earth | 60 / 6 | 1 / 1 | 145.0 / 145.1 |
| sw-earth-top | 80 / 10 | 1 / 1 | 147.1 / 148.1 |
| sw-pillar | 16 / 12 | 1 / 1 | 143.2 / 144.3 |
| sw-door | 104 / 12 | 1 / 1 | 140.3 / 138.6 |
| sw-frame | 130 / 22 | 1 / 1 | 145.2 / 144.4 |
| sw-corner | 40 / 8 | 1 / 1 | 146.0 / 146.2 |

Across 100,000 samples per GLB, at least 92.2% fell between 110 and 180 on each. The lowest silhouette overlap was 90.2% across 28 horizontal views. The near pieces meet 100 texels/m by area except for the enlarged cliff wash.

## Cliff study

The two views show the same 10 × 4 layout. I shuffled 20 of each cliff, staggering widths from 4 to 5.6 m. All 40 face forward, upright and unflipped. The ground, mist, horizon and figures are for scale and atmosphere.

The new cliff uses one continuous, left-right reflection of the rock wash, clear of the shelf. Its middle 90% spans 22.5 brightness levels against 32.7 on the original. Its open face and closed far mesh meet at the same zero-depth rim. Minimum silhouette overlap was 93.2%. I sampled 4,097 positions per edge against the matching cliff at each distance. Every difference stayed within 8 brightness levels.

## Tradeoffs

The crop uses 53% of the rock trim and averages 79 texels/m by area, with a minimum of 37. I can still see repeated ledges and faint rows head-on. The unchanged far mesh loses contrast at 50 m. The roots also repeat on long banks. The coping loses its shallow dip at the far switch. Wall-top overlap includes the end profile at the joint.

Use `node blender.mjs make.py cliff-b` for the near cliff and its checks, then `node blender.mjs make.py sheet` for the presentation. Running without arguments rebuilds the entire set.

The paintings paint/concept paint/crest paint/dry paint/forge paint/quiet-concept paint/quiet-horizon paint/quiet-lintel paint/quiet-rock paint/quiet-soil paint/quiet-timber paint/quiet-wall paint/wet lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.

- `sw-cliff-b-far.glb` is a copy of `sw-cliff-b.glb` (44 triangles): the flat far form lost its strokes and stood as a blank square beside `sw-cliff-far`. After building the set again, copy it again.
