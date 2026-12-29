# Canyon vault detective

| Asset | Triangles | Connected shells | Largest shell | Textures |
| --- | ---: | ---: | ---: | --- |
| Master | 39,432 | 94 | 28,462 triangles | body and head, 4096 × 4096 each |
| Far | 8,789 | 94 | 5,634 triangles | one 1024 × 1024 set |

Each GLB has one skinned mesh named `body`, 1.780 m tall. I counted connected components after welding identical positions across UV and material seams. Each count includes the main surface. The separate parts include the knot, ears, collar, webbing, belt cases, watch, laces and eyelets. Each set embeds quality 95 JPEG base colour, tangent normal (+Y) and occlusion / roughness / metallic (RGB). The master UV charts have at least 20 pixels of separation. The high surface used for baking had 627,728 triangles.

## Fit and limitations

I reviewed one render per action with a temporary rifle on `hold.R`. The GLBs omit the rifle. Its stock crosses the body in some clips meant for other equipment. The hair ends look chunky close up. The watch strap and lace edges lose definition on the far mesh.

Across 1,551 keyed poses, the largest estimated inward distance to the torso for a strap or webbing vertex was 15.1 mm in `out-front`. The largest estimate for the other fittings was 19.981 mm at the pale band in `out-front`. The rest-pose check found 0 master triangle centres within 4 mm of a similarly facing triangle on another shell (normal dot product above 0.9). These are sampled checks. They cannot exclude every hidden sliver or contact between samples.

## Rig comparison

`verify.py` compared the GLBs directly with `refs/cv-moves.glb`. Both matched all 40 bone names, the node hierarchy, rest transforms and inverse bind matrices. The master matched all 42 action names, lengths, channel targets, time samples and values exactly. The far file contains zero actions.

Durations in seconds are identical in source and master. The two aim poses have one key each.

| Action | Seconds | Action | Seconds |
| --- | ---: | --- | ---: |
| idle | 3.2000 | pistol-hold | 2.0000 |
| walk-f | 0.8000 | pistol-fire | 0.1500 |
| walk-b | 0.8000 | pistol-reload | 1.9000 |
| walk-l | 0.5333 | knife-hold | 2.0000 |
| walk-r | 0.5333 | knife-cut | 0.4500 |
| run-f | 0.5333 | throw | 0.6000 |
| run-b | 0.5333 | carry-low | 0.5333 |
| run-l | 0.5333 | draw | 0.5000 |
| run-r | 0.5333 | aim-up | 0.0000 |
| crouch | 3.0000 | aim-down | 0.0000 |
| crouch-f | 0.7333 | work | 2.0000 |
| crouch-b | 0.7333 | hit-front | 0.3500 |
| crouch-l | 0.5333 | hit-back | 0.3500 |
| crouch-r | 0.5333 | out-front | 1.4333 |
| jump | 0.3500 | out-back | 1.5333 |
| air | 0.8000 | out-side | 1.4000 |
| land | 0.3000 | out-crouch | 1.2667 |
| ladder | 1.2000 | glad | 2.5000 |
| rifle-hold | 2.0000 | lost | 2.5000 |
| rifle-fire | 0.1500 | stand-1 | 4.0000 |
| rifle-reload | 2.4000 | stand-2 | 4.0000 |
