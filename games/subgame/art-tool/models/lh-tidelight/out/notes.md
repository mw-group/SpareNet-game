# Tidelight

5,980 triangles at 2.370775 m, matching the reference height. The soles sit at zero. One embedded 1024 × 1024 base-color JPEG, quality 98. UV coverage is 87.4% with 8.3 px minimum island spacing.

**2 connected shells** after welding equal positions. The child has one continuous skin across the body and face objects, with identical weights at the neck. The open lantern is the second shell. Each of the three mesh objects has one connected component. I painted the harness onto the coat and joined the frame to it with two leather tabs.

## File comparison

Read both `refs/kid.glb` and `out/lh-tidelight.glb`. Mesh names and material assignments match for `body` (2,862, `wax`), `face` (2,300, `wax`), `frame` (818, `solid`).

All 15 bone names, parents, rest transforms and inverse bind matrices match. Both files use hips, chest, head, bob, pack, tail1, tail2, armL, foreL, armR, foreR, legL, shinL, legR, shinR.

All eight clip names, channels, key times and sampled values match exactly. Durations below run from first to last key. The first key is at 0.041667 s in both files.

| Clip | Reference span (s) | Export span (s) | Last key in both (s) |
| --- | ---: | ---: | ---: |
| caught | 1.083333 | 1.083333 | 1.125000 |
| cheer | 0.750000 | 0.750000 | 0.791667 |
| fly | 2.000000 | 2.000000 | 2.041667 |
| jump | 0.583333 | 0.583333 | 0.625000 |
| run | 0.750000 | 0.750000 | 0.791667 |
| slide | 0.583333 | 0.583333 | 0.625000 |
| stand | 3.250000 | 3.250000 | 3.291667 |
| stumble | 0.833333 | 0.833333 | 0.875000 |

The skin uses up to 3 influences. I checked 244 poses at 24 fps. Split vertices stayed together and no triangle reached zero area.

## Remaining issues

The shoulders narrow in flight. Raised sleeves can clip the hair and scarf, and the frame can clip the coat hem in the slide. Some motion poses extend below the ground plane.

Rebuild with `node blender.mjs make.py` from the project directory.
