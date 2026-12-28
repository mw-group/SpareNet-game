# Flowers 2

3,792 triangles · 1 closed shell after welding UV seams · 1.515964 m tall · one embedded 1024 × 1024 JPEG (quality 98)

The two apron panels follow the thighs independently. Their pockets echo the flower pinned to the kerchief. The base color uses 67 UV islands with more than 11 pixels between their bounding boxes.

## File comparison

I read both GLBs. Mesh and object names match (`body`), as do the material (`wax`), armature (`flowers2`), all 18 joint names, rest transforms and inverse bind matrices. Each vertex uses at most four normalized weights.

The bones in skin order are `root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`.

All 10 action names, channels, key times, sampled values and interpolation modes match exactly. Each clip begins at frame 1 at 24 fps. Durations below measure elapsed time from first sample to last.

| Motion | Source frames | Export frames | Source seconds | Export seconds |
|---|---:|---:|---:|---:|
| cheer | 1–31 | 1–31 | 1.2500 | 1.2500 |
| draw | 1–7 | 1–7 | 0.2500 | 0.2500 |
| fall | 1–27 | 1–27 | 1.0833 | 1.0833 |
| idle | 1–73 | 1–73 | 3.0000 | 3.0000 |
| kick | 1–13 | 1–13 | 0.5000 | 0.5000 |
| pass | 1–11 | 1–11 | 0.4167 | 0.4167 |
| run | 1–17 | 1–17 | 0.6667 | 0.6667 |
| sad | 1–91 | 1–91 | 3.7500 | 3.7500 |
| slide | 1–23 | 1–23 | 0.9167 | 0.9167 |
| sprint | 1–13 | 1–13 | 0.5000 | 0.5000 |

I checked 602 poses from the exported clips, including times between keys. No nonadjacent triangles crossed in those samples.

## Remaining compromises

The raised apron panel compresses noticeably at the belt in the slide. The smile and ear details are painted and stay fixed.
