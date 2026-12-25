# The Weighing Gate

All 11 GLBs embed the same 1024 × 1024 JPEG. The six near models measure at least 101 px/m by triangle area. Both materials use unlit base colour. Only the glass uses `lit_shine`.

| File | Triangles | Shells |
| --- | ---: | ---: |
| sw-road | 88 | 1 |
| sw-steps | 260 | 1 |
| sw-steps-far | 16 | 1 |
| sw-wall | 150 | 1 |
| sw-wall-far | 12 | 1 |
| sw-pier | 150 | 1 |
| sw-pier-far | 20 | 1 |
| sw-arch | 520 | 4 |
| sw-arch-far | 68 | 1 |
| sw-lamp | 638 | 13 + 1 glass |
| sw-lamp-far | 60 | 7 + 1 glass |

Shells count connected pieces within each mesh after joining coincident positions across UV and normal splits. Triangle totals include glass.

## Remaining compromises

The far lamp uses separate pieces and two flat hangers. Its silhouette overlap measured about 90% from front, back and sides, but 80% at one oblique angle. The paper slips disappear at the switch. The closed far wall and stairs differ at exposed ends, where the near meshes are open. The far stair slope also looks darker from overhead.

I checked the 50 m switch in Blender. Mist and motion in the game may change how visible it is. The mountain wash appears only on the sheet.

The paintings paint/ashlar paint/concept paint/distance paint/forge paint/paving paint/quarry lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
