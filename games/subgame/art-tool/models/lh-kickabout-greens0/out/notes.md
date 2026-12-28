# Greens · after closing

The model has **3,796 triangles** and **3 closed shells**. One continuous surface runs from the hat through the head, shirt, gloves and legs to the soles. Two separate apron tails follow the thighs during kicks. The single 1024 × 1024 JPEG supplies the base colour for `wax`. The UV islands have at least 12 pixels of clearance.

The standing height is 1.745810 m in both files. The new soles sit at zero. Each vertex uses at most 3 bone weights.

## What I would improve

The apron tails move a little stiffly on high kicks. The sleeves narrow during the diving saves, and the painted bow has little depth in profile.

## File comparison

I read `refs/greens0.glb` and `lh-kickabout-greens0.glb` after export. The mesh and material names match in both files (body and wax). All 18 bone names, the rest transforms, hierarchy and inverse bind matrices match. The joint order in both files is root, hips, spine, chest, neck, head, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR.

All 17 motion names and lengths match. The original sampled channels, times, interpolation and values are identical. Durations are elapsed seconds between the first and last keys at 24 fps.

| Action | Frame range | Reference (s) | Export (s) |
| --- | ---: | ---: | ---: |
| catch | 1–5 | 0.166667 | 0.166667 |
| cheer | 1–31 | 1.250000 | 1.250000 |
| diveL | 1–33 | 1.333333 | 1.333333 |
| diveR | 1–33 | 1.333333 | 1.333333 |
| draw | 1–7 | 0.250000 | 0.250000 |
| fall | 1–27 | 1.083333 | 1.083333 |
| hold | 1–67 | 2.750000 | 2.750000 |
| idle | 1–73 | 3.000000 | 3.000000 |
| kick | 1–13 | 0.500000 | 0.500000 |
| pass | 1–11 | 0.416667 | 0.416667 |
| ready | 1–55 | 2.250000 | 2.250000 |
| run | 1–17 | 0.666667 | 0.666667 |
| sad | 1–91 | 3.750000 | 3.750000 |
| slide | 1–23 | 0.916667 | 0.916667 |
| sprint | 1–13 | 0.500000 | 0.500000 |
| step | 1–15 | 0.583333 | 0.583333 |
| throw | 1–15 | 0.583333 | 0.583333 |
