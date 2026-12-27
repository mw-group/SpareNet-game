# Heavy actions

3,754 triangles, one connected body shell, zero loose pieces. One embedded 1024 × 1024 JPEG. The six mesh buffers and the image match sw-body.glb byte for byte. The 28 original binds match too. The four unweighted cloth bones match the maul locomotion rig. Weapons appear in the previews only.

## Export checks

| Action | Seconds | Keys per track | Slip mm | Body low mm | Prop low mm | Knees ° | Elbows ° | Peak ° per frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| push-board-heavy | 1.66 | 166 | 1.38 | -4.4 | 30.0 | 29.0–130.7 | 23.6–138.7 | 49.4 |
| rope-spool-heavy | 1.50 | 142 | 0.55 | -0.5 | 575.6 | 24.9–85.3 | 17.6–127.7 | 54.3 |
| rust-knife-heavy | 1.00 | 103 | 1.41 | -6.1 | 662.5 | 42.2–106.9 | 64.9–140.8 | 45.7 |

I sampled the exported skin and the fitted props at 180 Hz and at every key. Slip measures the span of the sole pivot in each plant after adding the game's linear travel. Low points are signed distances to the floor. Bends are signed flexion. Peak turn is parent-relative over 1/30 s. All 32 bones have linear rotation keys, with translation on the hips only. Root displacement is zero. The fitted props clear the skin outside the gripping hand, and the cloth bone segments clear the body beyond the first 15 mm of each attachment.

These are single actions. Both ends match the first maul-ready pose for the board and ready for the other two on every shared bone. The board and knife holds overlap travel by 20 ms. Hip compensation keeps those poses still in world space. The cast and pull holds are stationary in place.

- Board edge at 0.30 s is 30 mm above the ground. The rigid face comes upright from its setup slant by 0.594 s. Its centre reaches 2.400 m forward of the moving root at 0.88 s and stays there through 1.10 s.
- Cast at 0.50 s puts the fist 0.200 m right, 0.650 m forward and 1.400 m up. The spool points forward. The game supplies the loop for the 0.56–0.66 s hit.
- The knife reaches 1.900 m including travel at 0.46 s. Its centreline falls from 1.060 to 0.710 m at that depth by 0.54 s.

The board recovery is the part I would give more time. The long shaft has to come back quickly after the locked push. The knife also reads almost edge-on from a strict side view.
