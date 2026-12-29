# Piko at the fishing pier

110 movements cover 40 leg, 123 upper, 140 whole, 40 second-arm and 28 turret frames. The pier comes from the supplied first level. Q swaps the second pistol between forward and backward. E cycles its five angles. Tap a gallery card to step through it at 8×. The 110 strips use the pistol for armed poses. The 34 clips in `equipped/` show the intended long and shoulder weapons.

## Assembly

Align the hips in 160 × 128 cells. The mirror axis is x 72 and the ground starts at y 116. Use Rosa’s run and follow fields for the 2,976 travel cels. Transform each gun around its grip, then restore the upper’s `overGun` area. Align the second arm’s shoulder with `offShoulder`, `runShoulders[i]` or the follow entry. Its own pistol uses `offGun` and a local horizontal mirror after rotation when indicated. Draw both hand overlays and restore the face again. Empty hand cells belong to the 21 unarmed gestures. The joke includes its pistol. The special references the separate turret after the kick.

## Checks

- The ready pose spans y 46–115 with the aerial. Five upright head views measure 25 px. All 154 occupied pixels of the 16 × 10 face sample match the cast after palette mapping. The reclining head has its own drawing.
- All 4,920 waist pairings filled the central 7 × 7. Minimum overlap was 104 of 143 pixels. The covered face stayed unchanged in 10,880 primary and 1,360 secondary combinations.
- The 560 ms run covers 84 px at 150 px/s. Hip rows repeat 88, 91, 89, 86, 84. The 14 opaque sole pixels retreat 9 px per 60 ms contact, with zero world drift in either direction. Flight clearances are 1 and 7 px.
- All 3,498 nonempty native cells passed alpha, grid, isolated-pixel and edge checks. The sheets use 24 opaque colours in total. The 96-colour palette is an exact copy. Rosa’s seven big weapons are unchanged, including 13 laser pixels of #FFE578 absent from that palette.
- Each hero pose plots two boots, two hands, two shirt buttons, one pack and one spanner before occlusion. Fingers are grouped. Hidden digits cannot be counted individually. The deployed machine has three feet and no wheels.
- All 371 embedded Canvas renders at 8× matched the 2× sheet. No assembled mask matched Rosa. All 144 GIFs passed pixel and timing checks. Keyboard and touch callbacks passed. macOS denied Chromium startup, so browser layout and physical touch are unverified.

## Weakest poses

Counting from one, the far hand crowds the hair in climb-over 4. The boots overlap in swim 1 and 5. The forearm passes behind the curls in repair 4. Two forward pistols can partially overlap at similar angles.

## Rebuild

Run `sh build.sh` at the project root with Python, NumPy, Pillow, Node and the installed Canvas module. The six-pose design study in `review/keys.png` informed the hand-plotted poses. Rebuilding requires no image service.
