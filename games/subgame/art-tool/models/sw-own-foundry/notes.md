# Foundry • Four heavy attacks

3,754 triangles · 1 connected shell · 0 loose pieces · 1024 × 1024 embedded JPEG. The accepted geometry, normals, UVs, weights and image are unchanged. The 32 bones include the four unweighted cloth controls. Only the body ships in the GLB.

## Playback checks

Blender 5.1 reimported four single actions. All bones have linear keys at 30 fps with extra samples around contacts. The root remains fixed. The table covers every key and a 120 Hz interpolation pass. Slip tracks the sole pivot in world space after adding the game’s travel. Heights are minimum signed vertex heights. Turns are local over 1/30 s.

| Action | Seconds | Keys per track | Slip mm | Body mm | Tool mm | Knees ° | Elbows ° | Max turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ladle-heavy | 1.40 | 118 | 0.617 | -0.33 | 22.42 | 51.3–109.2 | 13.9–133.1 | 56.3 |
| prop-post-heavy | 1.36 | 116 | 1.390 | -1.34 | 0.00 | 27.0–113.1 | 28.9–122.2 | 49.6 |
| lead-cutter-heavy | 1.95 | 154 | 1.115 | -4.67 | 82.83 | 22.7–118.3 | 8.8–130.3 | 53.9 |
| kindling-axe-heavy | 1.24 | 158 | 2.154 | -4.19 | 907.96 | 42.0–92.1 | 26.9–141.6 | 54.3 |

All shared endpoint rotations match the source stances. Maximum joint position error was 0.0002 mm. There are no loops. No reversed bends, tool intersections outside the hand contacts, or cloth bone segments crossing the body were found in the sampled frames.

## Timing and handoff

On the attacking stroke, peak speeds occurred at 0.633 s for the bowl, 0.720 s for the shoe, 0.987 s for the cutter, 0.511 s for the axe edge and 0.787 s for the second palm strike. Sampled at 240 Hz in root space.

- **Ladle** starts and ends in pole-ready. The pose locks from 0.36 to 0.50 s. The 1.30 m mark travels from 1.300 to 2.400 m forward at 0.250 and 0.251 m high between 0.62 and 0.78 s.
- **Post** holds from 0.46 to 0.60 s. At 0.72 s the upright shoe is 1.200 m ahead at floor level. Replace the held timber with the stationary prop here. The hands separate and return to the body’s ready pose.
- **Cutter** holds from 0.44 to 0.60 s. Apply 0.60 m travel from 0.62 to 0.92 s. The level blade axis goes from 2.05 m to 1.21 m at 0.96 s and 0.35 m at 1.20 s. The left palm supports it 0.95 m along the blade.
- **Axe** holds the upper body from 0.22 to 0.34 s while footwork begins. Apply 0.80 m travel from 0.26 to 0.52 s. The edge stops 1.800 m ahead at 1.205 m high from 0.60 to 0.76 s. The left palm contacts the wrapped back at 0.80 s.

## Review

I would prefer a quieter opening turn on the ladle. The required pole-ready wrist starts with the mouth down, so the bowl rolls upright during the draw. The fixed mitten shape also limits how clearly the post release reads.

Rebuild with `node blender.mjs make.py`. The larger three-angle strips, Blender emission render and tool paths are in `tmp/`.
