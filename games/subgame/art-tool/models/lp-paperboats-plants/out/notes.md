# Paperboats · Garden pond

All nine exports use the same 1024 × 1024 base colour JPEG. Repeated petals, blades and leaflets reuse painted regions. Distinct regions have 11 px of UV clearance. The GLBs use unlit colour, with no vertex colours.

## Export checks

Each row compares a decoded GLB with its matching reference. Bounds are in metres in glTF X, Y, Z order with Y up. Box error is the largest absolute difference across all six limits. Shells count closed surfaces after welding UV seams at identical positions.

| File | Tris / max | Shells | Object and mesh | Materials | Min | Max | Box error | Origin |
|---|---:|---:|---|---|---|---|---:|---|
| flower0.glb | 510 / 510 | 1 | soft ✓ | wax, solid ✓ | -0.6836, -0.1050, -0.6445 | 0.7642, 2.2759, 0.6494 | 0.000000 | 0, 0, 0 ✓ |
| flower1.glb | 510 / 510 | 1 | soft ✓ | wax, solid ✓ | -0.6836, -0.1050, -0.6445 | 0.7642, 2.2759, 0.6494 | 0.000000 | 0, 0, 0 ✓ |
| flower2.glb | 510 / 510 | 1 | soft ✓ | wax, solid ✓ | -0.6836, -0.1050, -0.6445 | 0.7642, 2.2759, 0.6494 | 0.000000 | 0, 0, 0 ✓ |
| flower3.glb | 510 / 510 | 1 | soft ✓ | wax, solid ✓ | -0.6836, -0.1050, -0.6445 | 0.7642, 2.2759, 0.6494 | 0.000000 | 0, 0, 0 ✓ |
| grass0.glb | 304 / 320 | 8 | hard ✓ | solid ✓ | -0.8096, -0.1084, -0.6001 | 0.7998, 2.7681, 1.0034 | 0.000000 | 0, 0, 0 ✓ |
| grass1.glb | 260 / 270 | 6 | hard ✓ | solid ✓ | -0.7305, -0.1069, -0.6655 | 0.4878, 1.8701, 0.4429 | 0.000000 | 0, 0, 0 ✓ |
| clover.glb | 480 / 490 | 3 | soft ✓ | wax, solid ✓ | -0.9512, -0.1182, -0.8320 | 0.9771, 1.3306, 0.7358 | 0.000000 | 0, 0, 0 ✓ |
| mushroom.glb | 560 / 570 | 2 | soft ✓ | wax ✓ | -0.9336, -0.3960, -0.9937 | 1.0571, 2.1230, 1.1074 | 0.000000 | 0, 0, 0 ✓ |
| turf.glb | 260 / 270 | 6 | hard ✓ | solid ✓ | -0.4326, -0.1074, -0.4878 | 0.2158, 0.8062, 0.3262 | 0.000000 | 0, 0, 0 ✓ |

All nine files passed reimport in Blender. Object and mesh names, material names and face assignments match. The reference flowers and clover list an unused `solid` slot. Every face on those plants uses `wax`. All node transforms are identity. No intersections or gaps below 5 mm were found between triangles without a shared vertex.

The JPEG bytes match in every file. SHA-256 `9a607149e7e8cae3be20bffaf361d6a50df391f3157a988a5a8f3baf6abb06aa`.

## Art review

The daisy petals share a brush pattern that repeats up close. Some grass tips still show facets in profile. The small mushroom sits higher at the root, as in the reference.

Rebuild with `node blender.mjs make.py`.
