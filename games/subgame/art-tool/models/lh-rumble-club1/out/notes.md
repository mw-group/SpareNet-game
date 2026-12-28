# Honey · Club 1

5,986 triangles, 2,995 positions and 1 connected shell after welding UV splits. Closed surface with no boundary edges. 1.787723 m tall, with feet at zero. One 1024 × 1024 base colour JPEG at quality 99, with 83.1% UV coverage and at least 12 pixels between islands. Up to 4 weights per vertex.

## File comparison

Compared `refs/club1.glb` with `out/lh-rumble-club1.glb` after export. Mesh names match (soft), as do material names (wax) and all 16 bones (hips, chest, head, earL, earR, armL, foreL, handL, armR, foreR, handR, tail, legL, shinL, legR, shinR). Joint rest transforms, hierarchy, inverse bind matrices and all sampled animation data are identical. Durations below use the last sample minus the first sample, in seconds.

| Action | Source | Export |
| --- | ---: | ---: |
| cheer | 1.000000 | 1.000000 |
| clap | 1.250000 | 1.250000 |
| glad | 1.666667 | 1.666667 |
| idle | 3.250000 | 3.250000 |
| ready | 3.000000 | 3.000000 |
| sad | 2.583333 | 2.583333 |
| throw | 2.250000 | 2.250000 |

## Artist's note

I checked 187 sampled poses. The raised arms clip into the cheek fur during `cheer`. The throwing shoulder narrows at full rotation. The smile is painted, so the lowered head and shoulders carry the sad expression.

Rebuild with `node blender.mjs make.py`. Use `node blender.mjs make.py -- source` for the original turnaround.
