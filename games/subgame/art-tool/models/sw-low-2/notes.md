# The Low Pan · II

| Part | Near triangles | Far triangles | Near shells | Far shells |
|---|---:|---:|---:|---:|
| sw-eaves | 90 | 12 | 1 | 1 |
| sw-sinkfloor | 118 | 12 | 1 | 1 |
| sw-deadwall | 90 | 10 | 1 | 1 |
| sw-chimney | 69 | 10 | 1 | 1 |
| sw-crossbeam | 56 | 12 | 1 | 1 |
| sw-firstcasts | 260 | 12 | 3 | 1 |
| sw-firstlead | 38 | 12 | 1 | 1 |

Shells are counted after matching positions at UV and normal splits. Every file has one `hard` mesh and one unlit `set` material.

**Texture** — 1024 × 1024 JPEG. All 14 embedded image buffers match `refs/low.jpg` byte for byte. Their common SHA-256 is

`55862263e29f59a1125381ec2f0e9b5b6feeeb01b3f181f09f03e4cf40bcbad7`

Maximum measured UV stretch ratio across all triangles was 1.4945×. The fixed atlas reuses painted regions, so overlapping UVs do not have independent eight-pixel gutters.

**What still shows** — The 12-triangle `sw-firstcasts-far` fills in the handle, chair opening and spaces between casts. Silhouette overlap measured about 88% head-on, 86% from above and 84% side-on, with some lower oblique views. The change can show at 45 m. The distant eaves also simplify the rafter shadows.

**Rebuild** — Run `node blender.mjs make.py --proof`, then `python3 sheet.py` and `python3 verify.py`. The sheet reads the GLBs and their embedded JPEGs. Only the street view adds distance haze and contact shadows on the paving.
