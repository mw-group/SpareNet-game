# Maro

5,300 triangles · 2,652 geometric vertices · 1 continuous, closed shell · 0 detached shells  
One embedded 1024 × 1024 JPEG on the base colour of `wax`. Up to 4 bone influences per vertex.  
Soles at 0 m, crown at 1.7802734 m. This preserves the full ground-to-crown span, including 0.98 mm that was below ground in the source.

27 UV islands with a minimum gap of 11.8 px. No UV overlaps. No intersections between disjoint triangles detected in 1,066 poses sampled at 48 Hz from the GLB.

## File comparison

Both GLBs were read after export. The node hierarchy, rest transforms, inverse bind matrices, channel targets, interpolation and every motion sample match.

| Check | refs/maro.glb | lh-answerisle-maro.glb |
|---|---|---|
| Bones | hips, chest, head, armL, armR, legL, legR | hips, chest, head, armL, armR, legL, legR |
| Mesh | body | body |
| Material | wax | wax |

| Action | Source span (s) | Export span (s) | Source length (s) | Export length (s) |
|---|---|---|---|---|
| cheer | 0.04167–1.79167 | 0.04167–1.79167 | 1.75000 | 1.75000 |
| fish | 0.00000–3.79167 | 0.00000–3.79167 | 3.79167 | 3.79167 |
| pick | 0.04167–0.62500 | 0.04167–0.62500 | 0.58333 | 0.58333 |
| reel | 0.00000–1.04167 | 0.00000–1.04167 | 1.04167 | 1.04167 |
| sit | 0.00000–4.04167 | 0.00000–4.04167 | 4.04167 | 4.04167 |
| stand | 0.04167–3.79167 | 0.04167–3.79167 | 3.75000 | 3.75000 |
| talk | 0.04167–2.54167 | 0.04167–2.54167 | 2.50000 | 2.50000 |
| walk | 0.04167–0.70833 | 0.04167–0.70833 | 0.66667 | 0.66667 |
| wave | 0.04167–2.54167 | 0.04167–2.54167 | 2.50000 | 2.50000 |
| work | 0.00000–1.12500 | 0.00000–1.12500 | 1.12500 | 1.12500 |

## Finish

I shaped the sleeves a little lower so the wave clears the ear. They still narrow at the shoulders when both hands go up, and the lower brass buttons foreshorten in the deepest bend.

Rebuild from the project directory with `node blender.mjs make.py`. Use `node blender.mjs make.py -- ref` for the original turnaround.
