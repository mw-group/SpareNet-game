# The Underfloor · motion set

The four closed shells comprise one body (2,124 triangles) and three planks (68), for **2,192 triangles**. One embedded 1024 × 1024 JPEG supplies the unlit colour. The source mesh buffers, JPEG, skin, inverse binds, node hierarchy and rest transforms are unchanged. Only the eight new clips are included.

## Playback checks

I read back the GLB and skinned both meshes at 120 Hz, at 240 Hz for the narrow seam in `notice`, and at all strip times. All 34 bones have linear translation and rotation keys at 30 fps with additional fractional keys. The root stays fixed.

| Clip | Seconds | Keys per track | Samples | Elbow flexion | Peak wrist bend |
| --- | --- | --- | --- | --- | --- |
| notice | 0.60 | 19 | 155 | 30.2–73.4° | 46.4° |
| clutch | 2.70 | 91 | 335 | 30.2–101.1° | 87.0° |
| clutch-hold | 1.00 | 32 | 131 | 21.4–89.7° | 77.7° |
| hurt | 0.45 | 15 | 65 | 30.2–101.1° | 79.3° |
| open | 2.20 | 80 | 265 | 30.2–77.1° | 41.7° |
| killed | 1.60 | 50 | 203 | 44.4–98.9° | 40.9° |
| rise | 1.00 | 31 | 131 | 30.2–98.5° | 41.7° |
| die | 3.00 | 91 | 371 | 37.1–84.8° | 85.0° |

- **Clearance.** Across 1,656 samples, 0 nonadjacent triangle crossings in the body, through the boards or between boards. The elbows use a continuous pole direction and never straighten through lock. The knees fold back. Maximum skinning error against the controls was 0.0007 mm.
- **Floor.** The trap opening and hidden cavity allow deliberate submersion. Outside the opening, the deepest dip was 3.16 mm. From 0.55 s in `open` it was 0.34 mm. No STEP or game travel. Settled foot drift either side of the recoil in `killed` was 0.000 mm. Entry and exit are slides.
- **Joins.** The starting channels match `listens` exactly. Maximum position mismatch over the 12 pose joins was 0.000 mm. The two closed clips, `notice` and `clutch`, meet at 0.000 mm/s. The four tips pass below zero at 0.208, 0.275, 0.304, 0.333 s before returning to the listening pose.
- **Clutch.** All three high edges reach 0.150 m at 0.30 s. The outer pair reach 0.300 m at 36° and move 0.000 mm from 0.60 to 0.70 s. The middle fingertips span 0.805 m at frame 23. Their peak speeds are 9.24 m/s (R) and 9.10 m/s (L) during 0.8167–0.8250 s, inside HIT. They close at a mean height of 0.352 m and hold through 0.95 s. The final board closes at 2.65 s.
- **Endings.** `clutch-hold` links 0.85 s to 1.60 s of `clutch`. The latter pose also starts `hurt` and `die`. `open` leads into `killed`, then `rise`. In `die` the outer boards remain 17 mm above rest with the last tips visible.

## Art review

I reviewed three passes from the front, side and over the hero’s shoulder. The main revisions lowered the palms in `die`, tightened the grip and brought the arms closer to the floor during extraction.

The blink is the weakest detail. The eyes are painted, so the head dips and turns from the light. Dust at 0.30 s and the hero’s sword during 0.60–1.05 s of `killed` are game-side cues. Neither has a mesh or control in the supplied rig.

Rebuild with `node blender.mjs make.py`.
