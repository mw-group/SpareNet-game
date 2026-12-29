# Marmalade · Snowball fight

5,500 triangles, 1 connected shell after joining identical positions across UV and material seams, and one embedded 1024 × 1024 JPEG. The two unlit materials share that image. There are no other loose shells.

## Playback

All actions use 30 samples per second, starting at frame 0. The root stays at the origin. All 12 loops repeat their first sample exactly. The throw begins at the start pose of `aim`. The two get-ups begin at the matching fall poses. The big throw also ends at the start of `up-front`.

Move the character forward at **1.4 m/s** for `walk` (1.12 m per loop) and **3.4 m/s** for `run` and `carry-run` (1.70 m per loop). Each has two steps with a short airborne phase. The animation extras record the speed in metres per second.

| Action | Length | Loops | Ball leaves hand |
|---|---:|:---:|---|
| `idle` | 2.4 s | Yes | — |
| `walk` | 0.8 s | Yes | — |
| `run` | 0.5 s | Yes | — |
| `knead` | 1.2 s | No | — |
| `carry` | 2.0 s | Yes | — |
| `carry-run` | 0.5 s | Yes | — |
| `aim` | 1.0 s | Yes | — |
| `throw` | 0.7 s | No | 0.30 s · frame 9 |
| `throw-big` | 1.3 s | No | 0.80 s · frame 24 |
| `hit` | 0.5 s | No | — |
| `fall-back` | 1.1 s | No | — |
| `fall-front` | 1.1 s | No | — |
| `up` | 1.0 s | No | — |
| `up-front` | 1.0 s | No | — |
| `dizzy` | 2.0 s | Yes | — |
| `dodge` | 0.6 s | No | — |
| `slide` | 1.0 s | Yes | — |
| `glad` | 2.4 s | Yes | — |
| `glad-2` | 2.0 s | Yes | — |
| `sad` | 2.8 s | Yes | — |
| `sad-2` | 2.6 s | Yes | — |

Use the existing `hold.R` joint as the centre of a game-supplied snowball. In the sheet the small ball has a radius of 9.1 cm and appears from frame 21 of `knead`. The big one has a radius of 37 cm. Detach on the release frame, before the follow-through. The sheet shows the red team tint, the two sizes of preview ball and soft ground shadows. These are presentation elements. Snow impacts and the kicked lump are game effects.

## Facial expressions

The raised brows, rounded eye openings and crooked smile use the existing face loops. I adjusted their UVs, local skin weights, normals and paint. The brows pull up the centre of the muzzle a little during the frown. The eye highlights and amber rings are painted. The eyelids still close using their original 58 mm of travel.

`proof-face.png` pairs the previous and current mesh at rest and at six matching frames. Both bust views use the same camera, framing and unlit shader. The tail is omitted from these close-ups. The motion sheet shows the complete figure.

## File checks

I read `refs/sp-cat.glb` and `out/sp-moves.glb`. All 42 joints match by name and order, including `mouth.L`, `mouth.R` and `tongue`. Parent links, local rest transforms and inverse bind matrices match exactly. Maximum absolute rest-matrix difference is 0. Triangle indices, materials, and mesh data outside the face match. The JPEG retains the original compression blocks outside the painted area. A decoded pixel comparison found no differences outside the facial patch. Bone scales stay at 1.

I also compared the export with the previous motion library. All 21 action names, channels, interpolation modes, key times, values and clip metadata match exactly. The rebuild verifies the previous animation data against its saved digest and compares every animation buffer with the new file.

**Largest measured foot slip** was 0.0748 cm including interpolation, in `glad`. At the 30 Hz keys the largest cumulative slip during a plant was 0.000193 cm. I tracked skinned sole vertices within 2 mm of the ground on consecutive samples and added the game travel given above. For each planted interval I also measured the largest horizontal excursion from the first key at 11 evenly spaced points using glTF rotation interpolation.

Across every action the lowest vertex was 0.00174 mm above the floor at the keys and 0.00198 mm between keys. Both feet rise above the head joint in each fall. Each landing holds its final pose from frame 26 through frame 33.

## What still bothers me

The fixed lid travel makes the eyes a little wider than tall. On the way into a blink, the painted highlights compress with the eye. The whistle still reads best in close-up.

## Rebuild

Run `node blender.mjs make.py` from this folder. The script imports the reference, bakes the approved actions on the original skin, applies the face revision and renders both sheets from the exported data. The layout step uses the installed Python 3, NumPy and Pillow. To rebuild the optional two-view `preview.mp4`, run `node blender.mjs make.py -- reel` after the main build. This step uses the installed FFmpeg.
