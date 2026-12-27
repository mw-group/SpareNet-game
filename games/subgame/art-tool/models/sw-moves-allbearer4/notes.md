# The Bearer of All · Turning in place

6,214 triangles · 1 embedded 1024 × 1024 JPEG · 24 connected shells after welding UV splits (body 1, hill 22, lump 1).

The meshes, skin, rig, rest pose, material and JPEG match `refs/sw-allbearer.glb` exactly. The GLB retains the `lump` prop. As in the reference, the sheet omits it.

## Playback

Each loop lasts 1.00 s at 30 fps. All 33 joints have linear keys, including quarter frames and two extra keys at the seam. The root stays fixed. Apply +60°/s about glTF +Y for a left turn. Reverse the clip and the sign for a right turn.

The loops start in `stoops` and `leans` from `sw-allbearer.glb`, and `crawls` from `allbearer.glb`. Both the starting pose error and loop closure error are below 0.001 mm across all vertices.

## Checks on the exported file

At 240 Hz with game rotation, I measured the maximum distance between any two positions of each planted vertex, including wrist blends within 20 mm of the ground. This covers both playback directions and plants across the seam. Distances are in mm.

| Clip | Left / right sole slip | Left / right palm slip | Peak sole lift | Below floor | Seam velocity mismatch (mm/s) |
|---|---:|---:|---:|---:|---:|
| turn | 0.027 / 0.034 | — / — | 75.47 | 0.030 | 0.237 |
| turn2 | 0.031 / 0.028 | 8.804 / — | 75.47 | 0.031 | 0.259 |
| low-turn | 0.060 / 0.086 | 15.087 / 12.812 | 74.00 | 0.071 | 0.213 |

Seam speeds use one-sided derivatives of the skin. In the crawl each shin and foot turn together. The right palm rolls half a degree over the middle fingertip.

| Clip | Airborne intervals in frames | Knee bend | Elbow bend | Max chest to load lag |
|---|---|---:|---:|---:|
| turn | L foot 0.5–14.5, R foot 15.5–29.5 | 52.5–77.2° | 24.7–80.3° | 5.02° |
| turn2 | L foot 0.5–14.5, L hand 7.75–22.25, R foot 15.5–29.5 | 87.9–100.5° | 38.4–91.9° | 5.00° |
| low-turn | L hand 0–14.75, R knee 3–17.25, R hand 15–29.75, L knee 17.75–30 | 81.3–130.3° | 46.8–121.0° | 4.90° |

All knee and elbow bend directions stayed on the original side of the joint plane (minimum pole dot product 0.567). At 120 Hz, the triangle tests found zero arm or lower-leg crossings of the trunk, zero thigh crossings above the pelvis and zero arm-to-leg crossings.

The load follows chest yaw by 3.6 frames (0.12 s). The base contacted the back at every test. Neither upper tier intersected the body. Relative to the base, the tiers moved at most 16.2 mm from their starting positions. The lag angles compare changes from the starting stance.

There are no blows, hit speeds or warning holds. The black row shows support poses.

## Remaining caveat

The inner thighs and coat still compress at the hip crease in the low poses, including in the supplied starting poses. The close rear view shows this most clearly.

Rebuild with `node blender.mjs make.py`, then `python3 finish.py`. The second step checks the GLB and typesets the sheet and this report.
