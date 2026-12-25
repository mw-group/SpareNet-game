# Sword locomotion

3,942 triangles (3,754 body, 188 sword). 2 connected shells, one per mesh. One embedded 1024 × 1024 JPEG. The mesh data, weights, UVs, material, image, original bind matrices and every original `ready` track match the approved GLB.

Ten in-place loops at 30 fps. All 32 bones have linear keys, including the four unweighted cloth bones. The root stays fixed. Each loop returns to its own first pose. There are no one-shot actions or hit windows in this set.

## Checks on the exported file

I checked 2,390 poses across all keys and their midpoints. Slip is the greatest horizontal drift of a planted heel or toe vertex with game travel added, including contacts spanning the loop boundary. Floor depth includes the entire skinned figure and sword. Joint ranges are signed flexion angles. Turn is the largest local bone rotation over a 1/30 s interval.

| Action | Seconds | Keys per track | Slip mm | Floor depth mm | Knee ° | Elbow ° | Turn ° | Seam speed error m/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ready | 3.00 | 93 | 0.004 | 0.003 | 48.3–58.1 | 72.4–123.5 | 0.6 | 0.00012 |
| idle | 4.00 | 123 | 0.002 | 0.000 | 12.1–31.0 | 45.1–66.4 | 1.8 | 0.00003 |
| walk | 1.00 | 123 | 0.070 | 0.148 | 12.4–64.1 | 32.3–78.1 | 15.6 | 0.00004 |
| jog | 0.68 | 105 | 0.088 | 0.289 | 16.3–115.6 | 69.1–109.9 | 30.0 | 0.00010 |
| run | 0.60 | 147 | 0.120 | 0.291 | 18.3–142.1 | 65.1–118.8 | 37.6 | 0.00005 |
| strafeL | 0.80 | 123 | 0.049 | 0.102 | 38.6–92.5 | 95.7–126.9 | 18.7 | 0.00004 |
| strafeR | 0.80 | 123 | 0.051 | 0.108 | 36.1–90.9 | 94.8–126.9 | 18.1 | 0.00002 |
| back | 0.84 | 129 | 0.036 | 0.042 | 39.2–80.9 | 94.7–129.0 | 14.6 | 0.00005 |
| guard | 3.00 | 93 | 0.003 | 0.001 | 52.3–68.1 | 105.8–130.0 | 0.6 | 0.00005 |
| guard-walk | 0.92 | 141 | 0.204 | 0.082 | 40.0–86.5 | 105.8–130.0 | 14.4 | 0.00005 |

The endpoints match exactly. Maximum angular velocity difference at a loop boundary was 0.00015 rad/s. No reversed bends, blade intersections or cloth bone segments crossing the body were detected. Cloth follows the upper body and hips with 2–4 frames of delay. The checks cover bone paths only, since there is no garment mesh.

I reviewed 12 evenly spaced poses per loop from the side, front and rear three-quarter view with blade-tip paths. I revised the arm swing, knee recovery and foot placement, then checked the reimport at 5 m.

**Remaining limitation** — The lateral gather reads much more clearly from behind. From the side the feet overlap briefly, making the two strafe directions harder to distinguish.
