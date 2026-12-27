# Rope-gatherer · nine actions

The original mesh, skin, bone hierarchy, bind pose, UVs, normals, material and JPEG are unchanged. The original static buffer matches byte for byte. Only the nine new actions ship. All 28 bones have LINEAR tracks at 30 fps, with extra keys at fast changes and on the end guide.

- 6,039 triangles (5,535 body and 504 bundle), 23 connected shells after welding coincident UV splits. One 1024 × 1024 JPEG, unlit.
- The drum stays planted. No steps or game travel. Maximum plant slip 0.000 mm and root displacement 0.000 mm. Maximum error at the 6 m anchor 1.30 mm. Both grip sockets stay within 0.42 mm of their palm locations.
- Replayed 780 integer poses and 16 additional event poses. Floor and anchor checks include quarter frames (3,100 samples). Triangle tests found 0 crossings between the limbs and the mantle or drum on all keyed poses and at quarter frames through each strike. This test covers the spools, forearms and hands, excluding the shared shoulder seams.
- Elbow flexion 11.6° to 145.7° on the IK bend side. Minimum with fist above shoulder 29.0°. Maximum wrist bend 68.3°. The knot kept 100.0% of its projected pixels across held warnings in the front and 6 m depth tests.
- The eight clips with matching start and end poses close within 0.000 mm in position and 0.14 mm/s in endpoint velocity. Tether uses sits2. Snapped enters from noose at 2.60 s and returns to sits. All other boundaries use sits.

## Timing

Peak speed uses the chord between successive grip keys, divided by elapsed time and dated at the interval midpoint. Throw releases occur at the end of the fastest interval.

| Action | Seconds | Peak at striking grip | Below floor, mm |
| --- | ---: | --- | ---: |
| notice | 2.40 | — | 0.00 |
| noose | 4.00 | R 1.283 s (110.7 m/s) | 0.00 |
| snapped | 2.90 | — | 0.00 |
| press | 2.90 | L 0.975 s (113.6 m/s) | 0.00 |
| spool | 3.00 | R 1.273 s (114.3 m/s) | 0.00 |
| spool2 | 3.00 | L 1.273 s (114.3 m/s) | 0.00 |
| lash | 2.50 | R 1.217 s (135.4 m/s) | 0.00 |
| unwind | 3.00 | R 1.258 s (152.4 m/s) L 1.317 s (143.8 m/s) | 0.00 |
| tether | 2.00 | R 1.042 s (125.4 m/s) | 0.00 |

Noose circles take 10, 8 and 6 frames. The right winch winds 720° from 1.90 to 3.30 s and reaches 1.10× diameter. Outside the haul, winch roll relative to each arm stays locked to within 0.001° of its starting angle. Press spans 1.30 m across the grounded forearm and fist, with 0.21 mm of movement during the plant. Unwind ends at -360° of net chest rotation.

## Art review

The fixed rig still pinches a little at the cuff during the double wind. The bundle makes a tight bend over the raised press fist. Both show most clearly in profile.

Rebuild here with `node blender.mjs make.py final`, then `python3 review.py final`, `python3 plate.py` and `python3 report.py`. Review strips and the editable Blender action file stay in `tmp/`.
