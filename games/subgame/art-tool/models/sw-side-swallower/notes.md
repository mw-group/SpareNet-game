# Swallower of Weights · Heavy

Use **heavy** for all five actions. The accepted file contains two alternate meshes. Heavy has 6,796 triangles and light has 5,960, for 12,756 total. Each has 13 closed shells after welding UV splits, one body and 12 loose accessories. Both share one embedded 1024 × 1024 JPEG. All 14 static buffer views match the source byte for byte, including the texture, weights and inverse binds. The nodes and rest transforms are unchanged.

## Playback checks

30 fps, linear keys on all 35 joints, fixed root. Only gulp-set plays once. Measurements use the exported heavy skin every quarter frame, including both endpoints. Slip is the largest 3D error of any planted sole vertex from its fixed world contact after adding game travel. The floor column gives the lowest vertex relative to ground. Joint angles measure flexion from straight.

| Action | Time | Game travel | Slip mm | Floor mm | Knees | Elbows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| walk-left | 2.00 s | +X 1.60 m | 0.64 | -0.62 | 22.0–72.9° | 24.0–32.0° |
| walk-right | 2.00 s | −X 1.60 m | 0.71 | -0.68 | 21.7–76.5° | 24.0–32.0° |
| gulp-carry | 0.90 s | +Z 3.06 m | 5.77 | -3.72 | 30.0–71.3° | 64.1–86.9° |
| gulp-set | 0.90 s | Still 0.00 m | 5.77 | -2.48 | 36.0–79.6° | 22.5–77.2° |
| walk | 2.20 s | +Z 2.64 m | 0.86 | -0.46 | 36.9–65.5° | 26.7–29.4° |

- All four loops close exactly. Maximum incoming versus outgoing speed differences across local tracks were 0.0010°/s in rotation, 0.0036 mm/s in translation and 0.000004/s in scale.
- At least one foot stayed planted throughout. The smallest lateral gap between the soles in the side walks was 0.492 m. The left leg carries the keys' extra weight and lifts less.
- No reversed knee or elbow bends and no intersecting nonadjacent triangles on heavy. These actions have no blows, HIT frames or held warnings. The black row compares movement silhouettes.
- Gulp-set starts exactly on gulp-carry frame 0. The raised foot comes straight down by frame 3. At frame 12 (0.40 s), the midpoint between the two distal finger joints is 1.200 m forward and 0.200 m high. Frame 27 exactly matches the supplied idle start.

## Remaining limits

The supplied animations were idle, walk and float. I posed the carry from the description, so the transition from gulp at 1.70 s is unverified. The belly hides part of the trailing foot from the player camera. The gold figure marks the 1.8 m viewer at 2.5 m.

Rebuild with `node blender.mjs make.py`. Add `proof` to render larger three-view strips in `tmp/`.
