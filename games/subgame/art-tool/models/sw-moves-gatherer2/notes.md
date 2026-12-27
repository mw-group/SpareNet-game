# The Rope-Gatherer · Motion II

The original 6,039 triangles, 1,024 × 1,024 JPEG, weights, inverse binds and rest hierarchy are unchanged. There are 23 connected shells after joining UV splits for counting, 22 in the body mesh and one bundle. The new GLB contains only the eleven requested actions.

## Playback checks

I decoded every joint and skinned both meshes at all 932 samples, including endpoints. All 28 bones have linear translation, rotation and scale tracks at 30 fps. The table shows maximum depth below the floor and elbow bend from straight. The last column covers wrists above their shoulders.

| Clip | Seconds | Depth (mm) | Bend (°) | Raised minimum (°) |
| --- | ---: | ---: | ---: | ---: |
| grasp | 3.40 | 0.00 | 23.6–96.5 | 26.4 |
| glance | 1.10 | 0.00 | 26.3–96.5 | — |
| gather | 3.00 | 0.00 | 25.1–107.9 | 64.0 |
| hurt | 0.50 | 0.00 | 23.6–97.2 | — |
| hurt2 | 0.50 | 0.00 | 53.2–96.2 | — |
| open | 3.00 | 1.92 | 26.3–106.1 | — |
| killed | 1.60 | 9.67 | 41.5–70.9 | — |
| rise | 1.40 | 9.67 | 26.3–99.5 | 90.2 |
| ties | 6.20 | 8.46 | 51.6–133.8 | — |
| tied | 4.00 | 0.00 | 69.4–70.5 | — |
| die | 6.00 | 6.09 | 70.5–91.9 | — |

- Root translation stayed at zero. Drum slip was 0.000 mm. There are no steps. Maximum overhead anchor error before release was 0.005 mm.
- All 18 specified pose joins matched within 0.01 mm. In `tied` the back rose 20.00 mm and the seam velocity mismatch was 0.000 mm/frame.
- No arm or hand crossed the trunk in the triangle tests. The elbow plane changed by at most 11.7° per frame with no flips. Maximum wrist deflection was 45.4°.
- At 0.60 s in `open`, the breast landmark was 1.30 m forward and 1.41 m high. The hands stayed planted through the hold.
- There are no outgoing blows or attack warnings. The sheet shows held poses in black. In `killed` the breast response to the incoming thrust peaked at frame 18 (0.60 s, 2.11 m/s by centred difference). The sword belongs to the player.
- Both spools unwind 180° to 0.80 radial scale. The knot reaches 0.08 mm above the floor at 5.00 s. No vertex moves in the last second.

## Limitations

The six knots are acted with one continuous bundle. Its lower rings are bound to the left hand, so the rope stays across the open palm. The four fingers share curl controls. At close range there is some clipping at the rope grips and shoulder trim, and the soft sack compresses into the drum rim during the collapse.

## Rebuild

Run `node blender.mjs make.py` followed by `python3 proof.py` from this directory. The second command verifies the GLB, writes this report and the sheet, and saves the front, side and elevated game views in `tmp/reel-*.png`.
