# Great sword

20 linear actions at 30 fps with subframes. One connected body, 3,754 triangles, one embedded 1024 × 1024 JPEG. The mesh attributes, indices, original 28 inverse binds and image match sw-body.glb. Four unweighted cloth controls bring the skin to 32 joints. The root stays fixed. Both weapons are absent from the GLB.

## Readback

I checked every exported key and each 30 fps frame. Slip is horizontal travel from first contact at the ball of the foot with game travel added. The two floor columns give the lowest height above ground, including the crossguard and pommel. Grip is left socket error on the two-hand handle passages. Idle, guard, the transfers to the blade and the throw have separate hand targets. Angles are in degrees. Turn is the largest local rotation over a 30 fps frame.

| Action | s | Keys per track | Slip mm | Body mm | Steel mm | Grip mm | Knees | Elbows | Turn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| great-light1 | 1.50 | 249 | 0.01 | -1.7 | 98.2 | 0.00 | 3.5–114.4 | 37.9–134.7 | 40.1 |
| great-light2 | 1.52 | 252 | 0.01 | -2.3 | 98.2 | 0.00 | 20.1–117.5 | 10.8–139.5 | 36.5 |
| great-light3 | 1.62 | 220 | 0.01 | -3.5 | 98.2 | 0.00 | 31.8–133.3 | 21.9–141.0 | 58.2 |
| great-heavy | 1.95 | 290 | 0.00 | -6.7 | 0.2 | 0.00 | 23.6–110.8 | 10.8–132.4 | 52.6 |
| great-run-hit | 1.48 | 252 | 0.01 | -5.3 | 98.2 | 0.00 | 3.5–130.0 | 45.9–141.7 | 48.1 |
| great-roll-hit | 1.26 | 210 | 0.01 | -7.6 | 98.2 | 0.00 | 50.6–134.3 | 10.8–103.1 | 33.6 |
| great-fall-hit | 1.25 | 164 | 0.00 | -7.1 | 0.6 | 0.00 | 47.9–131.8 | 67.7–144.3 | 42.9 |
| great-kill | 1.60 | 203 | 0.00 | 0.0 | 98.2 | 0.00 | 32.1–99.4 | 10.8–128.9 | 41.0 |
| great-backstab | 1.50 | 194 | 0.00 | 0.0 | 98.2 | 0.00 | 3.5–76.8 | 47.5–144.3 | 51.9 |
| great-ready | 3.00 | 93 | 0.00 | 0.0 | 78.5 | 0.00 | 50.5–58.3 | 66.8–85.4 | 0.9 |
| great-idle | 4.00 | 123 | 0.00 | 0.0 | 0.0 | 0.00 | 27.3–38.2 | 86.7–115.9 | 1.8 |
| great-walk | 1.00 | 123 | 1.41 | -0.0 | 1018.6 | 0.00 | 12.4–64.1 | 44.1–125.7 | 13.5 |
| great-jog | 0.68 | 105 | 0.12 | -0.0 | 908.0 | 0.00 | 16.3–115.6 | 41.4–119.1 | 25.3 |
| great-run | 0.60 | 147 | 0.82 | -0.0 | 123.0 | 0.00 | 18.3–142.1 | 62.8–97.2 | 36.6 |
| great-strafeL | 0.80 | 123 | 9.07 | -0.0 | 87.0 | 0.00 | 38.6–92.5 | 81.0–106.1 | 18.7 |
| great-strafeR | 0.80 | 123 | 8.63 | -0.0 | 87.0 | 0.00 | 36.1–90.9 | 80.0–106.4 | 18.1 |
| great-back | 0.84 | 129 | 0.33 | -0.0 | 87.0 | 0.00 | 39.2–80.9 | 77.1–99.6 | 14.6 |
| great-guard | 3.00 | 93 | 0.00 | 0.0 | 580.4 | 0.00 | 54.3–79.7 | 85.1–94.8 | 0.4 |
| great-guard-walk | 0.92 | 141 | 0.26 | -0.0 | 580.4 | 0.00 | 40.0–86.5 | 77.5–101.0 | 14.2 |
| great-toss | 0.72 | 121 | 0.00 | 0.0 | 98.2 | 0.00 | 46.9–66.7 | 50.3–134.8 | 51.8 |

## Contacts

Metres relative to the stationary root. These are tip centres except for kill and backstab, which use the point on the blade at the target distance. The ground strokes put the lower edge of the 12 cm blade on the floor.

| Action | s | Right | Forward | Up |
|---|---:|---:|---:|---:|
| great-light1 | 0.66 | 0.041 | 2.898 | 1.155 |
| great-light2 | 0.62 | -0.001 | 2.897 | 1.306 |
| great-light3 | 0.70 | 0.024 | 3.402 | 1.050 |
| great-heavy | 1.00 | -0.030 | 3.001 | 0.061 |
| great-run-hit | 0.58 | -0.021 | 2.893 | 1.009 |
| great-roll-hit | 0.48 | 0.004 | 2.702 | 0.491 |
| great-fall-hit | 0.05 | -0.011 | 2.453 | 0.061 |
| great-kill | 0.60 | 0.006 | 1.100 | 1.000 |
| great-backstab | 0.55 | -0.022 | 1.000 | 1.145 |
| great-ready | 0.00 | 0.448 | -1.610 | 0.150 |

Maximum joint position difference was 0.0002 mm at the ready and combination joins and 0.0002 mm across loop seams. Maximum joint orientation difference at the joins was 0.00003 degrees. Maximum measured seam velocity difference was 0.0009 m/s. The heavy hold moved at most 0.0000 mm over 0.44–0.60 s.

The largest two-hand socket error sampled halfway between keys was 3.41 mm. The lowest body vertex at those samples was -7.6 mm. Tip speed peaked within all seven hit windows, at 0.6825 s, 0.5975 s, 0.6625 s, 0.9825 s, 0.5625 s, 0.5025 s, 0.0475 s respectively.

Triangle tests found 0 sampled blade overlaps outside the deliberate left-hand contacts and 0 cloth bone crossings. The cloth check tests bone centre lines. There is no cloth mesh.

## Review

I reviewed the strokes from the side, front, rear quarter and as rear silhouettes. I revised the elbow paths, shoulder carry, landing, extension of the heavy cut and cloth clearance. The accepted leg cycles are retained.

The most compressed movement is the fall into the floor strike in 0.05 s. The mannequin has one finger control per fist, so the open guard palm and stacked idle grip are approximations. The idle hands stack on the handle with the right socket fixed at the fist, leaving the pommel above them.
