# Windbend wheels

The reference and export checks below read positions, node transforms and names directly from the GLBs. Coordinates are in metres, in glTF X, Y, Z order.

| File | Triangles / limit | Shells | Node / mesh / material in both files | Origin in both | Maximum bounds error |
| --- | ---: | ---: | --- | --- | ---: |
| `wheel.glb` | 968 / 980 | 1 | `wheel` / `wheel` / `solid` | (0, 0, 0) | 0.000 mm |
| `spin.glb` | 868 / 910 | 1 | `wheel` / `wheel` / `solid` | (0, 0, 0) | 0.000 mm |

Both references and both exports span (-0.080078125, -0.330078125, -0.330078125) to (0.080078125, 0.330078125, 0.330078125). The axle is on X, centred at the origin. All four nodes have identity transforms.

Both models are closed and manifold after welding UV seams. Both have outward normals and every triangle has an altitude above 10 mm. The tyre, rim, brake and hub share one surface. The five open spokes become a solid disc with painted motion streaks on `spin`.

Both files embed the same 1024 × 1024 JPEG at quality 98. The tyre, rim and brake use the same UVs. Opposite sides reuse the same paint. The closest distinct atlas regions are 15 pixels apart.

JPEG SHA-256 `02b0069d1c69abc1af3653632ac7b85b3a16fca6b442fc5db24b487202e02b74`

**Close-up limit**  The spoke openings have angular corners, and the painted brake drillings look flat at grazing angles.
