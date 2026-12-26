# Striker · motion study

2,748 triangles. The body and hammer form 2 connected shells after welding UV splits. One embedded 1024 × 1024 JPEG. All 14 original non-animation buffer views, including bind matrices and image, compare byte for byte. The nodes, meshes, skin and materials match the reference.

The reference controls import a missing `refs.rig` helper. The build supplies the IK and matrix math in `rig.py` and reads the approved standing pose directly from the GLB.

## Playback

12 actions at 30 fps, each with linear rotation and translation keys on all 24 bones. Root travel is zero. The game supplies 0.8 m for each of the three steps. I placed the unmarked target for `alone` 1.629 m ahead and 5 cm to the striker’s left. The hero, partner, sword and ground effect are external to these clips.

| Blow | Fastest frame | Time (s) | Edge speed (m/s) | Contact ahead (m) |
|---|---:|---:|---:|---:|
| first | 24 | 0.800 | 59.61 | 2.200 |
| second | 43.5 | 1.450 | 59.61 | 2.200 |
| again | 27 | 0.900 | 59.61 | 2.200 |
| ring | 39 | 1.300 | 67.13 | 0.900 |
| alone | 24 | 0.800 | 49.68 | 1.629 |

Speed is the incoming speed of the midpoint of the actual striking edge, including game travel. Distance is measured from the moving root. Each peak ends at first contact.

## Checks on the exported GLB

5,716 samples at eighth-frame intervals plus authored subframes. Slip is the largest horizontal span of a boot vertex during continuous contact within 5 mm of the floor, with game travel added. The floor column gives the lowest skinned vertex. Flexion is signed against the bend plane of the proximal bone, with zero at full extension. The last column counts limb and trunk crossings by region and sample, using triangle intersections at 1,823 half-frame and extra key times. Shared edges are excluded.

| Action | Seconds | Slip mm | Floor mm | Knee ° | Elbow ° | Trunk |
|---|---:|---:|---:|---:|---:|---:|
| notice | 0.90 | 0.03 | -0.07 | 14.0–41.5 | 45.7–93.2 | 0 |
| first | 2.60 | 7.10 | -0.67 | 10.0–76.1 | 11.9–115.4 | 0 |
| second | 3.10 | 5.93 | -0.62 | 9.9–75.3 | 11.9–115.4 | 0 |
| again | 2.55 | 7.24 | -0.63 | 18.1–80.0 | 11.9–115.4 | 0 |
| ring | 3.10 | 9.29 | -5.63 | 18.1–108.3 | 31.8–105.7 | 0 |
| amiss | 2.10 | 6.61 | -0.86 | 13.6–110.1 | 49.1–132.1 | 0 |
| alone | 1.30 | 0.17 | -3.06 | 49.8–83.2 | 5.6–124.6 | 0 |
| hurt | 0.45 | 0.00 | -0.01 | 25.0–29.9 | 49.1–90.6 | 0 |
| open | 2.20 | 9.09 | -4.88 | 25.0–111.6 | 44.9–119.9 | 0 |
| killed | 1.60 | 0.05 | -10.17 | 94.3–106.4 | 13.0–86.1 | 0 |
| rise | 1.00 | 10.74 | -4.88 | 25.0–111.7 | 13.0–111.0 | 0 |
| die | 2.80 | 9.52 | -2.40 | 25.0–112.8 | 47.6–114.3 | 0 |

All standing endpoints match the first pose of `stands`. The joins into `again`, `amiss`, `killed` and `rise` match to under 0.01 mm. The `alone` loop closes at rest, with zero speed on both sides.

## What still shows

The apron is sewn into the same surface as the shirt. The waist straps stretch when the plate opens. Some adjacent faces overlap in tight folds at the apron hinge, elbows and wrists. The rigid fists cannot open, so the haft briefly crosses the socket rims during release and regrip.

Rebuild with `node blender.mjs make.py`. The larger strips in `tmp/` show front, side and an elevated view from behind the 1.8 m hero position. I set the hero 2.5 m ahead, with the camera another 1.73 m back and about 1.08 m above the crown.
