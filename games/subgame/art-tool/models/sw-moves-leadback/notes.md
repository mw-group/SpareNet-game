# Lead carrier · motion set

3,798 triangles in two meshes, 3 connected shells after joining coincident UV splits. One 1024 × 1024 embedded JPEG, unlit Ash material. The geometry, image, weights, inverse binds, rest transforms and hierarchy match the reference. Only the eleven new actions are included.

All clips use linear keys at 30 fps with extra samples for fast motion and half-frame boundaries. The fixed root has no channel, as in the supplied publisher. Every other joint is keyed. Add forward travel in the game along Blender −Y or glTF +Z.

## Playback checks

I decoded the GLB at 120 Hz. Slip measures the largest 3D displacement of a planted sole vertex from first contact, with game travel added. Depth includes all vertices, even hair and cloth. Flexion is signed at both elbows and knees. Axis distance measures the closest sampled limb axis to the pelvis–spine–chest–neck line, excluding the joint attachments.

| Clip | Seconds | Slip mm | Depth mm | Flexion ° | Axis distance mm |
|---|---:|---:|---:|---:|---:|
| haul | 2.10 | 1.50 | 1.38 | 2.2–121.3 | 528 |
| heave | 2.60 | 1.93 | 1.84 | 2.2–142.2 | 461 |
| topple | 3.00 | 0.85 | 3.11 | 2.4–130.8 | 492 |
| backfall | 2.50 | 0.71 | 2.03 | 2.2–122.9 | 525 |
| shove | 1.35 | 0.89 | 0.74 | 9.9–108.8 | 517 |
| hurt | 0.50 | 0.48 | 0.39 | 56.0–82.0 | 555 |
| open | 2.20 | 0.30 | 4.16 | 48.9–134.9 | 504 |
| killed | 1.60 | 0.99 | 5.96 | 2.2–141.2 | 470 |
| rise | 1.00 | 0.88 | 2.31 | 50.4–132.3 | 539 |
| die | 2.40 | 0.12 | 1.19 | 20.7–137.7 | 508 |
| notice | 0.90 | 1.55 | 2.98 | 2.2–82.9 | 546 |

At 120 Hz the limb axes crossed the skinned torso triangles 0 times. The six idle-to-idle clips close within 0.0000 mm in position and 0.045 mm/s in velocity. The largest seam between haul at 1.30 s and topple, open and killed, or killed and rise is 0.0003 mm.

## Impact timing

Speed uses the centre of the vertices most heavily weighted to the named striking part. Times are the midpoints of the fastest 1/120 s intervals, including travel. Both slams land at floor level 1.60 m forward.

| Clip | Part | HIT s | Peak s | m/s |
|---|---|---:|---:|---:|
| haul | Left fist | 1.10–1.28 | 1.121 | 31.4 |
| haul | Right fist | 1.10–1.28 | 1.121 | 31.3 |
| heave | Left fist | 1.60–1.78 | 1.663 | 49.3 |
| heave | Right fist | 1.60–1.78 | 1.663 | 49.1 |
| backfall | Slabs | 0.80–0.95 | 0.846 | 34.2 |
| shove | Left shoulder | 0.60–0.72 | 0.629 | 15.7 |

## Review

The heave lift is still very quick after the low hold. Its fists stagger around the hip to clear the stepping leg. Close up, the upper arms overlap the rope and slab edges during the lift. The deepest knee folds also pinch the skin. The axis checks measure pass-throughs and allow surface contacts.

The unlit strips in `tmp/film-*.png` show the front, side, view above the hero and sheet angle. Rebuild with `node blender.mjs make.py`.
