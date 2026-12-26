# Pendulum  /  motion checks

4,344 triangles across two connected shells, with 3,754 on the mannequin and 590 on the pendulum. One embedded 1024 × 1024 JPEG. The original mannequin UVs and all sampled body texels are unchanged. The pendulum artwork was resampled into free atlas space. The weapon is rigidly weighted to gripR.

## Exported playback

All 32 joints have linear rotation tracks, with translation on hips and root fixed at the origin. I checked every key and a 120 Hz grid. Slip measures 3D drift at the planted ball of the foot after adding the specified game travel. Depth is the largest penetration of any skinned vertex. Joint turns compare successive 30 fps poses in parent space. Positive flexion means the joint bends in the intended direction.

| Action | Seconds | Keys | Slip mm | Depth mm | Knees ° | Elbows ° | Max turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| pendulum-light1 | 1.40 | 140 | 1.05 | 1.06 | 19.3–84.0 | 11.7–103.9 | 45.7 |
| pendulum-light2 | 1.40 | 142 | 0.51 | 0.38 | 15.0–80.1 | 13.5–101.9 | 32.8 |
| pendulum-light3 | 1.40 | 140 | 0.45 | 0.34 | 21.7–93.0 | 13.5–119.7 | 37.7 |
| pendulum-heavy | 1.60 | 168 | 0.61 | 0.45 | 20.7–89.4 | 45.3–121.8 | 58.5 |
| pendulum-run-hit | 1.25 | 123 | 0.39 | 0.26 | 12.3–116.7 | 11.7–102.0 | 51.9 |
| pendulum-roll-hit | 1.08 | 123 | 0.51 | 0.39 | 14.5–121.7 | 31.0–107.7 | 44.8 |
| pendulum-fall-hit | 1.10 | 89 | 0.65 | 0.38 | 49.4–133.7 | 10.2–112.8 | 55.6 |

## Timing

Speed peaks refer to the fastest keyed interval of the outgoing attack, measured at the disc centre 1.25 m along the rod. Hold drift is the largest displacement of any weapon vertex over 0.95–1.01 s. Positive lateral distance is to the wielder’s right.

| Attack | Peak speed time | Side at 0.98 s | Height at 0.98 s | Hold drift |
|---|---:|---:|---:|---:|
| light1 | 0.537 s | -1.999 m | 1.216 m | 16.3 mm |
| light2 | 0.538 s | +1.998 m | 1.215 m | 9.9 mm |
| light3 | 0.537 s | -2.036 m | 1.392 m | 17.8 mm |
| heavy | 0.718 s | — | — | — |
| run-hit | 0.505 s | — | — | — |
| roll-hit | 0.397 s | — | — | — |
| fall-hit | 0.038 s | — | — | — |

The first two sweeps cross the centreline at 0.54 s about 2.35 m ahead. At the first link the disc centre is 90° left of forward and the haft points 95° left. Light2 holds that position to 0.24 s. The heavy reaches 2.450 m forward at 1.162 m high at 0.75 s. The fall starts with 50 mm of foot clearance and touches down at 0.05 s with the disc centre 0.800 m forward.

Both combo joins match all bones at 0.98 s. Light1 and heavy start at maul-ready, and every clip ends there. These are one-shot actions with no repeating loops. The third-to-first transition uses the game’s blend.

No pendulum intersections outside the gripping hand, left forearm or hand crossings through the torso or legs, or cloth bone crossings through the body were detected in the sampled poses.

## Art review

Three rounds of side, front and rear three-quarter strips informed the lower kneel, shorter left-side recovery and wrist adjustments. The fastest part of the heavy still feels abrupt close up. The roll recovery has only 0.22 s to get back to the shoulder.
