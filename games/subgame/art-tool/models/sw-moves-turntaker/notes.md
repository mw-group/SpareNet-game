# The Turn-Takers

3,200 triangles in three connected shells (1,552 for each man and 96 for the strap). One embedded 1024 × 1024 JPEG, unlit. The original geometry, skin, inverse binds and JPEG match the source byte for byte. All 45 bones have linear rotation keys in all 18 actions. The scene root stays at zero.

## Playback checks

Checked 8,245 poses from the exported GLB, including every 30 fps frame. Sole and ground tests include eighth-frame interpolation. Joint and coat tests use every baked sample.

- The greatest horizontal spread of a planted sole vertex was 3.48 mm across the scripted flat-foot intervals. Both charges include the game's 1.8 m advance from 0.58 to 0.88 s. The airborne pivot, heel rolls and deliberate slides into lying positions are outside those intervals.
- Lowest skinned vertex was 12.9 mm below the plane. Charge heights at frame 12 were 2.50 m for A and 2.50 m for B.
- Elbow and knee flexion ranged from 1.9° to 151.6°. The smallest signed knee hinge sine was 0.047. No knee reversal. Arm bend planes use elbow poles.
- The closest limb centreline sample was 1.00 chest radii from the torso centre. This uses 11 points per segment against both ribcage ellipsoids, excluding the shoulder sockets. It can miss surface clipping.
- Largest channel difference at the 30 specified pose joins was 6.7e-18 after matching quaternion signs. The nine returning actions close with 0 endpoint error and 0 change across the first and last intervals.
- In the final poses of die and die2, hand surfaces come within 0.3 and 1.0 mm. Shoulder surfaces come within 2.2 mm.

## Blows

| Action | Hit (s) | Peak (s) | Speed (m/s) | Extent |
|---|---:|---:|---:|---|
| bump | 0.80–0.95 | 0.829 | 23.8 | 1.40 m shoulder joint |
| bump2 | 0.80–0.95 | 0.829 | 14.2 | 1.39 m head joint |
| swing | 0.90–1.15 | 1.012 | 154.2 | 2.70 m toe radius |
| swing2 | 0.90–1.15 | 1.012 | 150.2 | 2.70 m toe radius |
| sag2 | 0.90–1.02 | 0.900 | 31.6 | 1.10 m behind root |

Speed tracks the shoulder cap, brow, left toe or upper back with game travel applied. Peak times are midpoints of the fastest intervals, rounded to 1 ms. The back lands at 0.900 s. Extents use the fixed root.

## What still shows

The eyes and hair have no separate controls. Head motion carries the waking and sleeping cues. The source carry poses already compress the two coats by about 39 and 80 mm on a grid of chest-normal probes. I preserved those joins and eased the surfaces apart during movement. The largest positive separation at the closest probe during continuous carries was 2.0 mm. Sleeves, fingers and the strap can still clip during the handover and descent.
