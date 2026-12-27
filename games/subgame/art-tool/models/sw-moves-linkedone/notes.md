# Hand over hand

1,200 triangles · 602 welded vertices · 1 closed shell · 0 loose pieces · one 512 × 512 JPEG. Mesh, UVs, texture, skin, 20 joints and bind pose match the reference. Only the seven actions below are in the GLB. Each has linear keys on all bones at 30 fps with extra samples for fast motion.

## Playback checks

I sampled the exported skin every eighth of a frame and at every key (2,702 poses). Floor is the lowest vertex relative to the iron. Bends are angles between links, with 0° straight. Crossings count samples with any intersection between triangles that share no vertices, including limb against trunk.

| Action | Seconds | Floor mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|
| clutch | 1.90 | -0.41 | 37.0–130.5 | 12.0–14.4 | 0 |
| fallen | 1.30 | -3.82 | 11.8–130.1 | 12.2–85.7 | 0 |
| hurt | 0.45 | -6.14 | 70.3–140.9 | 14.0–14.2 | 0 |
| open | 2.20 | -9.88 | 27.5–130.1 | 3.4–28.0 | 0 |
| killed | 1.60 | -11.08 | 53.6–127.3 | 3.4–24.3 | 0 |
| rise | 0.90 | -9.48 | 27.1–130.1 | 3.4–28.0 | 0 |
| die | 2.80 | -0.05 | 5.8–130.1 | 12.7–15.8 | 0 |

No reversed bends. The minimum signed knee flexion was 0.58° and both elbows stayed on the positive side of their bind planes. Maximum vertex error against the controls was 0.0023 mm at whole frames.

The root stayed at zero. Both return clips (clutch and hurt) close at the first lies pose. The specified lies joins and open → killed → rise match within 0.001 mm. The first and last 0.1 frame of each clip have zero velocity, so the join speed difference is 0 mm/s.

## Clutch

- The upper coat held at 700.1–700.2 mm from 0.35 to 0.70 s. The left elbow moved less than 0.001 mm relative to the root. It slides with the body once the game starts pulling at 0.55 s.
- I added 700 mm of uniform forward travel from 0.55 to 0.85 s. Both feet trail clear of the floor during travel (minimum 43.5 mm). For each separate contact within 15 mm of the floor, maximum foot displacement from first contact was 18.1 mm left and 16.6 mm right.
- At 0.800 s the centre of the right hand was 0.00 mm off centre, 1200.0 mm forward and 350.0 mm high. Sampled every 1/64 frame, peak world speed was 34.46 m/s at 0.8034 s for the hand and 34.34 m/s at 0.8034 s for the wrist. Both fall inside the hit window. Killed is the victim's reaction to an external sword.

## Art review

I reviewed 12 even samples per clip from the front, side and above the hero, plus the black warning at 6 m. I revised the collapse, sword recoil, forearm clearance and reach over four passes.

The grasp is the compromise. The right hand is a rigid spread palm and the left is a fixed fist. A turn of the wrist suggests closing from the game camera. The fingers still look open in profile.
