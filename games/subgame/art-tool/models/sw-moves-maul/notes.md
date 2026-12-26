# Maul · motion checks

**4,448 triangles** across two connected components. The mannequin has 3,754 triangles and the maul has 694. Each is one shell after welding UV splits. One embedded 1024 × 1024 JPEG holds both. The maul islands use spare atlas space. Decoded RGB values under the body triangles match the original exactly.

Blender 5.1 reimported eight actions on the 28 original joints and four unweighted cloth joints. Each action has linear rotation keys on all 32 joints and a stationary root. All eight are one-shots, so there is no loop seam.

## Measurements from the GLB

Tested every key and 120 samples per second. Slip is the largest movement of a planted sole pivot after adding the specified constant-speed game travel, including toe-off. Depth measures the lowest skinned vertex below the floor. Turn is the maximum parent-relative rotation over a 30 fps frame. Peak is the time of greatest head speed at 1.245 m along the shaft.

| Action | Seconds | Keys per joint | Slip mm | Depth mm | Knees ° | Elbows ° | Turn ° | Peak s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| maul-light1 | 1.45 | 129 | 1.99 | 0.80 | 28.1–95.0 | 4.4–95.7 | 48.7 | 0.587 |
| maul-light2 | 1.50 | 111 | 1.14 | 0.30 | 34.5–95.5 | 4.4–103.2 | 43.6 | 0.637 |
| maul-heavy | 1.85 | 144 | 2.79 | 2.92 | 36.2–121.0 | 4.4–101.6 | 57.6 | 0.847 |
| maul-run-hit | 1.50 | 125 | 4.12 | 0.76 | 18.3–144.6 | 4.4–125.5 | 59.6 | 0.680 |
| maul-roll-hit | 1.30 | 111 | 2.58 | 2.83 | 29.1–109.6 | 4.4–96.9 | 41.6 | 0.478 |
| maul-fall-hit | 1.30 | 89 | 2.88 | 2.88 | 43.5–117.9 | 20.4–105.2 | 38.6 | 0.038 |
| maul-kill | 1.60 | 108 | 0.39 | 0.23 | 45.6–95.8 | 4.4–97.6 | 46.1 | 0.588 |
| maul-backstab | 1.50 | 102 | 0.65 | 0.43 | 44.9–83.4 | 4.4–97.8 | 46.4 | 0.521 |

The six timed sweeps and drops peak inside their hit windows. The ram and backstab peak just before contact. Triangle checks found no maul contact outside the gripping hand, no left-arm crossing of the torso or legs, and no cloth guide crossing beyond its attachment area.

- Ready matches the original hip and foot positions. The right grip sits at 1.180 m. All finishes return to ready. The second swing matches the first at 1.06 s within 0.01 mm.
- Heavy clears the floor by 0.100 m at 0.76 s. The lowest head vertices land 2.200 m ahead at 0.86 s, 2.100 m at 0.72 s on the run and 0.900 m at 0.05 s on the fall.
- At 0.60 s the ram reaches 1.100 m forward at a shaft height of 1.000 m. At 0.55 s the backstab head center is 1.000 m forward and 1.150 m high.

## Review

I reviewed side, front and rear three-quarter strips in three passes. The run's elbow path and the knee landings needed the most work. The overhead recovery still feels brisk. On heavy, the upper body and maul hold from 0.42 to 0.58 s. The legs begin compensating at 0.56 s to keep both soles planted when game travel starts.
