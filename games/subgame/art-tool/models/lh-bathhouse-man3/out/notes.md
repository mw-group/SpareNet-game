# Bathhouse Guest · Jade

6,266 triangles in 1 closed, connected shell. Height 1.398874 m. The soles sit on Z = 0 in Blender. Each vertex has at most 3 bone weights.

One 1024 × 1024 JPEG base color map. The 23 UV islands cover 85.9% of the atlas with a minimum gap of 10.0 px.

## Playback

I used the striking hand in the serve and forehand clips (`handL`, negative X) for the separate paddle. The other hand makes a fist. A 26 mm cylindrical grip clears the opening. The actual bat was unavailable for a fit test.

I saw some clipping where the arms pass close to the head. It affects `cheer` (frames 1–25), `glad` (frames 5–10), `smash` (frames 4–8). I kept the source motions intact. The mesh stayed connected at every sampled frame.

## File comparison

I compared `refs/man3.glb` with `out/lh-bathhouse-man3.glb`. Mesh `soft` and material `wax` match. All 14 bone names, parent links, rest transforms and inverse bind matrices match.

`hips`, `chest`, `head`, `tail`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `legR`, `shinR`.

All 12 action names and time ranges match. The export samples every frame at 24 fps and retains every original key value. Durations below run from the first key to the last.

| Action | Reference (s) | Export (s) | Frames |
|---|---:|---:|---:|
| back | 0.750000 | 0.750000 | 1–19 |
| cheer | 1.000000 | 1.000000 | 1–25 |
| chop | 0.833333 | 0.833333 | 1–21 |
| clap | 1.250000 | 1.250000 | 1–31 |
| fore | 0.833333 | 0.833333 | 1–21 |
| glad | 1.500000 | 1.500000 | 1–37 |
| idle | 3.250000 | 3.250000 | 1–79 |
| ready | 2.333333 | 2.333333 | 1–57 |
| run | 0.416667 | 0.416667 | 1–11 |
| sad | 1.666667 | 1.666667 | 1–41 |
| serve | 1.250000 | 1.250000 | 1–31 |
| smash | 1.000000 | 1.000000 | 1–25 |

Rebuild with `node blender.mjs make.py`.
