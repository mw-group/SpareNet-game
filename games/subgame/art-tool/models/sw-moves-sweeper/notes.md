# The Sweeper

Nine new clips, 30 fps, linear keys on all 21 bones. The 2,381 triangles, 6 loose shells after welding UV and wrist splits (5 body and 2 tool shells before joining the shared wrist), single 1024 × 1024 JPEG, weights, joint tree, rest pose and inverse binds match the source. The original binary data before the animation tracks is byte-identical. No old clips are included.

## Playback checks

I skinned the exported GLB at 3,830 samples, every eighth frame plus the remaining key times. Distances below are in mm. Slip is the upper bound on horizontal drift of each sole vertex per plant, including the game's forward travel. The second slip column includes shoes within 10 mm of the ground.

| Clip | Seconds | Below floor | Slip | Slip ≤10 mm high | Elbow angle | Triangle crossings |
|---|---:|---:|---:|---:|---:|---:|
| bow | 1.70 | 0.12 | 0.00 | 0.00 | 71.1–168.5 | 0 |
| sweep | 3.50 | 0.18 | 0.00 | 3.61 | 70.6–165.5 | 0 |
| nudge | 1.50 | 0.00 | 0.00 | 0.00 | 76.5–156.8 | 0 |
| hurt | 0.60 | 0.00 | 0.00 | 0.00 | 152.8–168.5 | 0 |
| clang | 0.70 | 0.03 | 0.00 | 0.00 | 133.5–154.0 | 0 |
| open | 2.20 | 0.04 | 0.00 | 0.01 | 88.0–168.4 | 0 |
| killed | 1.60 | 0.02 | 0.00 | 0.00 | 82.4–138.9 | 0 |
| rise | 1.10 | 0.10 | 0.00 | 0.11 | 81.1–168.5 | 0 |
| die | 3.00 | 0.73 | 0.00 | 8.93 | 77.4–153.9 | 0 |

Root translation stays zero. Maximum grounded board error is 0.18 mm. Elbow planes turn at most 2.3° between checks, with no reversal or limb crossing the trunk. The five returning clips close at waits. The open → killed → rise chain also meets at rest. Maximum seam errors are 0.0000 mm in position and 0.0015 mm/s in speed.

## Contact

- **sweep** travels 4.600 m in four plants. The front face peaks at 5.111 m/s **forward** throughout 1.05–1.95 s, held 1.100 m ahead of the root. Its fastest motion in any direction is the downward knock at 0.618 s (17.56 m/s).
- **nudge** moves 1.500 m across the front during HIT. The leading end peaks at 16.59 m/s at 0.777 s.
- **killed** receives the thrust at 1.300 m. The center of the breast stays between 1.287 and 1.306 m until withdrawal. The sword belongs to the other actor.

## Art review

Four Blender passes. I checked 12 evenly spaced views per motion from the front, side and above the hero, plus black silhouettes at 6 m. The least convincing detail is the last fold. The bell's top ring belongs to the collar, so the bell rolls against the hem while still tethered. The sleeves settle over the handle and the face-up board lies ahead. Arm reach stretches by up to 8.4% at the widest pull.

Build with `node blender.mjs make.py`, then `python3 -B deliver.py` for checks, film strips and the sheet.
