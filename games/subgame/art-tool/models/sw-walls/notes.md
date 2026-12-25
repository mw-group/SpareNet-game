# Weighing Gate · III

All 24 GLBs embed the same 1024 × 1024 JPEG. The bottom right holds the distance trims. The single material is `set`, with unlit base colour. Each mesh is `hard`.

The two counts in each column are near / far. Shells count connected surfaces after welding coincident positions. Brightness is area-weighted sRGB luma.

| Module | Triangles | Shells | Brightness |
|---|---:|---:|---:|
| sw-wall-mid-a | 34 / 6 | 2 / 2 | 145.5 / 145.6 |
| sw-wall-mid-b | 40 / 6 | 2 / 2 | 145.6 / 145.6 |
| sw-wall-top | 78 / 10 | 1 / 1 | 147.0 / 147.2 |
| sw-low | 38 / 8 | 1 / 1 | 147.2 / 147.3 |
| sw-cliff | 66 / 8 | 1 / 1 | 149.7 / 149.9 |
| sw-cliff-top | 84 / 10 | 1 / 1 | 150.8 / 150.9 |
| sw-cliff-corner | 72 / 8 | 1 / 1 | 149.8 / 150.1 |
| sw-earth | 60 / 6 | 1 / 1 | 145.0 / 145.1 |
| sw-earth-top | 80 / 10 | 1 / 1 | 147.1 / 148.1 |
| sw-pillar | 96 / 12 | 1 / 1 | 141.2 / 141.3 |
| sw-door | 104 / 12 | 1 / 1 | 140.3 / 138.6 |
| sw-frame | 130 / 22 | 1 / 1 | 145.2 / 144.4 |

Across 100,000 samples per GLB, at least 92.2% fell between 110 and 180 on each. The lowest silhouette overlap was 90.2% across 28 horizontal views. Near triangles meet 100 texels/m by area.

## Tradeoffs

The joins stay open on both versions. A closed rectangular wall takes 12 triangles and would cap the joins. The middle walls therefore have two skins. The swinging door is closed, with the ring in shallow relief. Only the low wall and frame have a 30 cm buried skirt.

I can still pick out the roots in a long run. The two lost capstones simplify to one dip at distance, most visible against clear sky.

Run `node blender.mjs make.py` to rebuild. The mist, painted horizon, floor and scale figures are presentation elements only.

The paintings paint/concept paint/crest paint/dry paint/forge paint/quiet-concept paint/quiet-horizon paint/quiet-lintel paint/quiet-rock paint/quiet-soil paint/quiet-timber paint/quiet-wall paint/wet lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
