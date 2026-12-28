# Answer Isle · island buildings

All nine GLBs passed the comparison with their matching references. The 10,468 triangles use one byte-identical 1024 × 1024 base colour JPEG per file, encoded at quality 98 with 4∶4∶4 sampling. Repeated materials reuse the same UV regions. The 50 painted regions have at least 10 pixels between them, including edge bleed.

## Export check

Bounds are in metres in glTF X, Y, Z order. Each minimum and maximum matches the reference exactly. Each node has the identity transform and its origin at (0, 0, 0). The front faces +Z in glTF and −Y in Blender. The small ground offsets follow the source files.

| Asset | Triangles / limit | Shells | By mesh | Minimum XYZ | Maximum XYZ | Names, materials, origin |
|---|---:|---:|---:|---|---|---|
| hut | 2004 / 2770 | 1 | 1 + 13 | -1.9692 · -0.0698 · -1.6899 | 1.9692 · 3.3398 · 2.0200 | match |
| oto | 1680 / 2160 | 2 | 2 + 8 | -1.7964 · -0.0698 · -1.5698 | 1.7964 · 3.0952 · 1.7002 | match |
| shed | 714 / 1230 | 2 | 2 | -1.2998 · 0.0098 · -1.1333 | 1.2998 · 2.2915 · 1.4526 | match |
| stall | 2262 / 2390 | 1 | 1 | -1.7715 · 0.0000 · -0.9751 | 1.7725 · 2.5356 · 1.1201 | match |
| glass | 1060 / 1340 | 1 | 1 | -2.5801 · 0.0000 · -1.2798 | 2.5801 · 2.2402 · 1.2798 | match |
| bath | 1460 / 1520 | 2 | 2 + 1 | -1.9502 · -0.0366 · -1.3462 | 1.9502 · 2.3862 · 1.0474 | match |
| shrine | 438 / 510 | 1 | 1 + 4 | -0.4502 · 0.0000 · -0.4502 | 0.4502 · 1.6001 · 0.4502 | match |
| frame | 440 / 490 | 1 | 1 | -1.5498 · -0.0298 · -0.7065 | 1.5498 · 3.4917 · 0.7065 | match |
| site | 410 / 440 | 3 | 3 | -1.1001 · 0.0000 · -0.8501 | 1.1001 · 1.5000 · 0.8501 | match |

Shells count connected surfaces after welding identical positions across UV, normal and material seams. The next column counts each mesh separately, with `hard` using `solid` first. A second value means `hard-light` using `lit_shine`. The lights are the cottage glazing, bath water and shrine panels. The greenhouse stays open as in the reference.

The shortest exported edge measures 11.9 mm. The checks found no zero-area faces, triangle piercings or overlapping near-parallel faces within 5 mm. All primitives carry positions, normals and UVs. There are no vertex colours, morph targets, cameras, lights or Draco compression.

## Art review

I would like more variation in the rear clapboards. The pale greenhouse ribs lose contrast on bright ground, and the stall canopy obscures some produce at steep angles. The sheet uses unlit Workbench renders at individually fitted scales. Soft ground shadows belong to the sheet only.

Rebuild with `node blender.mjs make.py`. Add `review` to render extra angles and the two game-distance previews into `tmp/`.
