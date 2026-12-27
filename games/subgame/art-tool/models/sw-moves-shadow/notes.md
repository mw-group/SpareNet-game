# Shadow

3,754 triangles · 1 continuous shell · 1 embedded 1024 × 1024 JPEG · 32 bones · 30 fps

The body, UVs, normals, skin weights, original bind matrices and colour atlas match the accepted file byte for byte. The sword and old actions are omitted. Four unweighted cloth bones follow the torso and thighs with 3–4 frames of drag. No cloth segment crossed the skinned body at a sampled key.

## Measurements from the exported GLB

| Motion | Seconds | Keys per track | Slip mm | Below floor mm | Knees ° | Elbows ° | Peak ° per frame |
|---|---:|---:|---:|---:|---:|---:|---:|
| asks | 4.60 | 213 | 0.002 | 0.00 | 32.9–76.0 | 40.0–130.6 | 15.4 |
| asks-on | 3.00 | 93 | 0.000 | 0.00 | 34.3–37.9 | 40.0–40.0 | 0.4 |
| goes-down | 3.20 | 149 | 0.011 | 0.00 | 50.4–133.2 | 20.5–127.1 | 16.6 |
| waits | 5.00 | 153 | 0.000 | 0.00 | 105.2–126.9 | 46.0–51.4 | 0.4 |
| lifts | 5.20 | 270 | 0.775 | 0.00 | 16.1–119.6 | 22.1–130.0 | 18.6 |

Every track is linear. The tests cover every frame and the extra keys. Slip measures displacement from each plant, using a fixed heel or toe pivot during sole rolls. No clip specifies game travel. Root displacement is 0 mm. Bends are signed and turns are parent-relative at 30 fps.

- Both ends of `asks` and the start of `goes-down` match `ready` across all 28 original joints within 0.001 mm and 0.001°. The combat seams preserve the original finger pose.
- `asks-on` duplicates 1.20–4.20 s of `asks`. At 1.20 s the palms are 500 mm apart, 550 mm forward of the brow and level with it. They sink 30 mm.
- `goes-down` ends exactly at `waits`. The supporting palm stays within 0.6 mm of the floor on frames 55–67. The seated pelvis clears it by 0.8 mm at frame 66.
- Both loops close with 0 mm position error and zero linear and angular velocity difference. All boundary channels match.
- `lifts` uses the same relaxed pose at both ends because the references contain no `idle`. The knee is 1.4 mm above the floor at 1.10 s. The grips are 220.0 mm apart and 431 mm forward at 2.70 s, behind the intended partner centred 300 mm ahead.

## Art review

Four passes of 12 samples from the side, front and rear three-quarter views. I adjusted the pickup, wrist support, seated folds and release. The main compromise is the hand silhouette. The shared finger pad opens and curls, but the thumb still merges into the palm from some angles. The game supplies the second character during the lift.
