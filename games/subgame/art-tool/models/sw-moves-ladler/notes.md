# The Ladler

11 actions at 30 fps, with linear keys for all 22 bones. The accepted skin, bind pose, materials and JPEG are unchanged. The two shells total 2,800 triangles, with 2,760 in the body and 40 in the lead. One 1024 × 1024 JPEG.

## Contacts

I sampled the exported skin at 240 Hz. Slip is the greatest displacement of any planted sole vertex, including the game’s 0.50 m of forward travel from 0.60 to 0.80 s. The floor column measures penetration. It excludes the submerged tool during `fill`. Level measures the height range across the flat part of the liquid.

| Action | Length (s) | Slip (mm) | Floor (mm) | Level (mm) |
|---|---:|---:|---:|---:|
| notice | 0.90 | 0.02 | 0.02 | 0.037 |
| pour | 2.70 | 0.29 | 0.25 | 0.151 |
| scoop | 1.90 | 0.47 | 0.45 | 0.038 |
| scoop-empty | 1.90 | 0.53 | 0.46 | — |
| fill | 1.70 | 0.10 | 0.09 | 0.263 |
| hurt | 0.45 | 0.25 | 0.20 | 0.122 |
| hurt-empty | 0.45 | 0.36 | 0.27 | — |
| open | 2.20 | 0.31 | 7.20 | 0.236 |
| killed | 1.60 | 0.13 | 9.92 | — |
| rise | 1.10 | 0.31 | 7.94 | — |
| die | 2.80 | 0.08 | 3.30 | 0.005 |

## Strikes

Peak incoming speed at the bowl centre, measured over the frame ending at contact. Sampling at 240 Hz gave the same peak times.

| Action | Frame | Time (s) | Speed (m/s) | Reach (m) | Ground gap (mm) |
|---|---:|---:|---:|---:|---:|
| pour | 33 | 1.10 | 54.75 | 2.400 | 1.00 |
| scoop | 24 | 0.80 | 57.72 | 2.000 | 1.00 |
| scoop-empty | 24 | 0.80 | 50.46 | 2.000 | 1.00 |

## Rig checks

Root travel was zero. No limb crossed the trunk in the triangle tests at 60 Hz and 240 Hz around impact. The minimum signed offsets toward the knee and arm poles were 94.4 and 97.8 mm. Both stayed positive. Peak liquid height variation on whole frames was 0.0005 mm.

The two scoops and two hurt reactions close within 0.000 mm and 0.000 mm/s. The other actions are one-shots. The specified joins, including open → killed → rise, differ by less than 0.001 mm.

At 0.55 s in `fill`, the bowl pivot is 0.900 m forward and 0.350 m below the feet. The final hood-to-rim gap in `die` is 0.49 mm.

## Close-up limitations

The fixed liquid disc gives the pour a raised white lip but cannot curl into a hanging drip. The fork is fused to the sleeves. In `die` I retract the handle using its existing bone and compensate the bowl scale to let the hood meet the rim. The shaft looks thin at the end in profile.
