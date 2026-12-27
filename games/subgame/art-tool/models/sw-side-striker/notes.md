# Striker · side steps

3,200 triangles in two closed shells after welding export splits. Body 2,952, hammer 248. One embedded 1024 × 1024 JPEG, unlit `Foundry_ink`. The mesh, texture and inverse bind data match the source byte for byte. All 24 bones, their hierarchy and rest transforms are unchanged.

Only `trudge-left` (+X) and `trudge-right` (−X) are included. Each runs for 36 frames at 30 fps, 1.20 s. The game supplies 1.00 m/s throughout. Each boot advances 0.624 m then 0.576 m over two reach-and-close steps. The heavier right boot takes the shorter lift in both directions. The bars below each strip mark planted intervals.

## Readback

Sampled the exported skin at 1/8-frame intervals and at all additional keys. Slip bounds the displacement of every sole vertex over each plant after adding game travel, including plants across the seam.

| Loop | Slip L / R (mm) | Lowest point (mm) | Hammer clearance (mm) | Knee flexion | Elbow flexion | Hammer lag (frames) |
| --- | --- | --- | --- | --- | --- | --- |
| trudge-left | 0.086 / 0.033 | -0.072 | 111.4–241.8 | 25.8–66.6° | 56.0–102.2° | 4.50 |
| trudge-right | 0.051 / 0.055 | -0.054 | 83.8–274.0 | 28.4–68.8° | 51.3–100.7° | 4.50 |

- At least one foot planted at all 297 samples per loop. Minimum lateral gap between soles 145.2 mm. Knees bent forward and elbows outward throughout. No joint reversals, body self-intersections or hammer intersections.
- Root translation zero and rotation fixed. All bones have 153 linear translation and rotation keys per track. First and last keys are identical. Maximum local speed mismatch at the seam was 0.018 mm/s and 0.013°/s.
- Maximum absolute yaw was 3.4° at the hips, 3.6° at the chest and under 0.001° at the head. Hammer lag measures the lateral swing relative to the hips at two transfers per cycle.
- Tested 0.16 s linear crossfades from `stands` with time fixed at the first poses and with both clips advancing. No crossings in either test. Lowest point during blending was -7.8 mm. Maximum off-hand grip offset was 2.31 mm from the shaft axis.
- No blows, impact peaks or held warnings. The black row shows passing step poses. Reviewed front, side and elevated strips from behind a 1.80 m hero at 2.50 m.

**Remaining compromise.** The hammer briefly overlaps the right shin in front view. The boot is easier to follow from above.

Rebuild with `node blender.mjs make.py`. The missing `refs.rig` math helpers are supplied by `rigmath.py` for the accepted controls.
