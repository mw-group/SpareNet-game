# Armed jogs

15 in-place loops at 30 fps. Each lasts 0.60 s and covers 2.82 m when the game adds 4.7 m/s. All 32 bones have linear rotation tracks. Only the hips have a translation track. The root stays at rest.

The accepted mesh has **3,942 triangles** (3,754 body, 188 sword), **2 connected shells** (one each) and **one 1024 × 1024 JPEG**. The original geometry, UVs, normals, weights, material, JPEG and 28 inverse binds match the reference. All four unweighted cloth joints match the game skeleton.

## Playback checks

I sampled the exported skin at 191 keyed times and 190 midpoints per loop. The feet support the body on frames 0–5 (left) and 9–14 (right). I added game travel and checked the ball of each foot, ankle and toe every 0.01 frame. Slip is an upper bound from the horizontal span of each point. Speed is measured against travel before adding game movement.

| Action | Slip mm | Speed m/s | Sole min mm | Sword min m | Knee ° | Elbow ° | Max °/frame |
|---|---:|---:|---:|---:|---:|---:|---:|
| jogL | 0.07 | 4.67–4.73 | 0.51 | 0.617 | 22.6–112.1 | 74.5–121.6 | 30.0 |
| jogR | 0.12 | 4.64–4.76 | 0.50 | 0.580 | 22.7–112.3 | 72.9–124.5 | 30.1 |
| jog-back | 0.04 | 4.68–4.71 | 0.53 | 0.572 | 25.4–92.6 | 77.4–126.6 | 21.5 |
| great-jogL | 0.07 | 4.67–4.73 | 0.51 | 0.532 | 22.6–112.1 | 78.1–120.0 | 30.0 |
| great-jogR | 0.12 | 4.64–4.76 | 0.50 | 0.458 | 22.7–112.3 | 88.8–123.7 | 30.1 |
| great-jog-back | 0.04 | 4.68–4.71 | 0.53 | 0.528 | 25.4–92.6 | 95.8–128.5 | 21.5 |
| axe-jogL | 0.07 | 4.67–4.73 | 0.51 | 1.047 | 22.6–112.1 | 106.9–133.8 | 30.0 |
| axe-jogR | 0.12 | 4.64–4.76 | 0.50 | 1.012 | 22.7–112.3 | 107.1–129.5 | 30.1 |
| axe-jog-back | 0.04 | 4.68–4.71 | 0.53 | 1.007 | 25.4–92.6 | 109.0–128.3 | 21.5 |
| maul-jogL | 0.07 | 4.67–4.73 | 0.51 | 1.073 | 22.6–112.1 | 74.9–101.5 | 30.0 |
| maul-jogR | 0.12 | 4.64–4.76 | 0.50 | 1.053 | 22.7–112.3 | 71.7–102.2 | 30.1 |
| maul-jog-back | 0.04 | 4.68–4.71 | 0.53 | 1.036 | 25.4–92.6 | 72.5–100.4 | 21.5 |
| pole-jogL | 0.07 | 4.67–4.73 | 0.51 | 0.863 | 22.6–112.1 | 98.4–125.4 | 30.0 |
| pole-jogR | 0.12 | 4.64–4.76 | 0.50 | 0.829 | 22.7–112.3 | 95.9–127.6 | 30.1 |
| pole-jog-back | 0.04 | 4.68–4.71 | 0.53 | 0.830 | 25.4–92.6 | 95.5–127.2 | 21.5 |

- Every left ankle reaches its lead at 0.540 s. The side turns peak at 49.4°. Each direction shares the same hip and leg data across all five guards.
- Every channel closes exactly. The largest joint closure error was 0.0000 mm and the largest difference in seam velocity was 0.00019 m/s. I compared one-sided velocities over 0.00005 frame.
- All signed bends stayed positive. The largest single-frame turns were 30.1° relative to the parent and 29.5° in world space. All 5,715 samples passed blade, guard, hilt and cloth segment checks against the skinned body, allowing hilt contact with the hands. Blender reopened all 15 actions at 18 frames each.
- All clips are loops, so there are no one-shot ready endpoints. The original ready poses supply the guard references. No reference actions are included.

## Art review

I reviewed three rounds of 12 poses per loop from the side, front and rear three-quarter view, with tip paths. I lowered the backward recovery, separated the passing thighs, cleared the maul wrist and adjusted the sword angle for a rear camera at 3.5 m.

The greatsword guard uses 13.3 cm between fists to hold the supplied sword’s short hilt. Its reference uses 24 cm. The fit on other equipped weapons and the final cloth drape remain unverified because only the mannequin and sword have meshes here.
