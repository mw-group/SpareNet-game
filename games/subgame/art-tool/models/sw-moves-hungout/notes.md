# The Hung-Out · motion set

1,596 triangles, one continuous cloth shell and two loose peg shells. One 512 × 512 JPEG. The first 240,908 binary bytes match the source, including geometry, skin, inverse binds and texture. All nodes and materials match. Only the nine new actions are included.

## Playback checks

30 fps, linear translation, rotation and scale on all 20 bones. `hurt` ends at frame 13.5. Blender checked every key and the midpoint of every interval, including the extra keys around impacts. Floor values are the lowest vertex in millimetres. Slip is the greatest horizontal travel of any single vertex during continuous contact within 15 mm of the floor. No STEP or game travel applies.

| Clip | Seconds | Samples | Floor mm | Slip mm |
| --- | ---: | ---: | ---: | ---: |
| `notice` | 0.90 | 55 | 106.0 | air |
| `drop` | 2.70 | 203 | 106.0 | air |
| `drop-hold` | 1.10 | 69 | 153.2 | air |
| `slap` | 1.50 | 151 | 100.4 | air |
| `hurt` | 0.45 | 109 | 101.8 | air |
| `open` | 2.20 | 241 | -0.4 | 1.50 |
| `killed` | 1.60 | 277 | 2.0 | 0.83 |
| `rise` | 1.00 | 157 | 2.5 | 0.20 |
| `die` | 4.00 | 241 | 1.0 | 3.83 |

- 1,503 poses, zero non-adjacent triangle intersections. No inverted joint transforms. Sleeve bends stayed on their IK pole side (3.7° to 76.8°). The largest leg or foot bend was 59.0°.
- Root travel was zero. Pinned peg heights stayed within 0.026 mm of 2.30 m.
- No cycling clips. The four returns to `hangs`, the two `drop-hold` joins at 1.00 and 1.70 s, and the `open` → `killed` → `rise` joins match within 0.001 mm. Endpoint speeds are zero.

## Contact

Speeds use the fastest skinned vertex with more than 75% weight on the named part. Times mark the middle of the sample interval.

- **Drop** held the belly at 1.90 m. The sweep narrowed through 1.15 m at 0.908 s. Left cuff 25.86 m/s at 0.902 s, right cuff 23.83 m/s at 0.915 s, lower hem 44.81 m/s at 0.923 s. HIT 0.90–1.05 s.
- **Slap** peaked at 29.32 m/s at 0.710 s. The palm centre crossed the front at 0.717 s, 1.71 m high and 0.93 m forward. HIT 0.65–0.78 s.
- **Killed** responds to the external sword. The centre of the breast reached 2.94 m/s at 0.606 s as it yielded to the thrust.

## Limits

The loose peg shares its weights with the corner, so they fly off the line together. The two cuffs overlap around the catch but cannot make two full turns. I used a pinched, edge-on fold for the slit. The continuous cloth cannot open a hole with these bones.

Rebuild with `node blender.mjs make.py`, then `python3 -B sheet.py`. The optional `python3 -B dailies.py` produces the three-view strips in `tmp/`.
