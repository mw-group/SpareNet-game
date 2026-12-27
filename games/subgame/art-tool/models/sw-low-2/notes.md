# The Low Pan · II

| Part | Near triangles | Far triangles | Near shells | Far shells |
|---|---:|---:|---:|---:|
| sw-eaves | 90 | 12 | 1 | 1 |
| sw-sinkfloor | 118 | 12 | 1 | 1 |
| sw-deadwall | 90 | 10 | 1 | 1 |
| sw-chimney | 69 | 10 | 1 | 1 |
| sw-crossbeam | 56 | 12 | 1 | 1 |
| sw-firstcasts | 420 | 60 | 3 | 3 |
| sw-firstlead | 38 | 12 | 1 | 1 |

Shells are counted after matching positions at UV and normal splits. Every file has one `hard` mesh and one unlit `set` material.

**Texture** — 1024 × 1024 JPEG. All 14 embedded image buffers match `refs/low.jpg` byte for byte. Their common SHA-256 is

`55862263e29f59a1125381ec2f0e9b5b6feeeb01b3f181f09f03e4cf40bcbad7`

Maximum measured UV stretch ratio across all triangles was 1.4945×. The fixed atlas reuses painted regions, so overlapping UVs do not have independent eight-pixel gutters.

**First casts** — I used the larger footprint of ±1.3 m in X and ±1 m in Y. The near mesh measures 2.55 × 1.98 × 0.55 m. The narrowest clear strip of floor is 39.6 cm near and 37.7 cm far. Both versions have three separate shells open only at ground level.

**What still shows** — The far chair fills the openings between the rails and the dog's ears and paws simplify. Near/far silhouette overlap is 87.2% head-on, 85.8% side-on and 87.0% from above. It falls to 78.0% at 45° around and 15° up, so the 45 m change can show. The distant eaves also simplify the rafter shadows.

**Rebuild** — Run `node blender.mjs make.py --proof`, then `python3 sheet.py` and `python3 verify.py`. The build preserves existing pairs outside the first casts. The sheet reads the GLBs and embedded JPEGs. Only the street view adds distance haze and contact shadows on the paving.
