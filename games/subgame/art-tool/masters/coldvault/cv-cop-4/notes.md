# Canyon vault detective

| Asset | Triangles | Connected shells | Largest shell | Textures |
| --- | ---: | ---: | ---: | --- |
| Master | 39,880 | 84 | 32,064 triangles | body and head, 4096 × 4096 each |
| Far | 8,990 | 84 | 6,524 triangles | one 1024 × 1024 set |

Each file contains one 1.780 m skinned mesh named `body`. Shell counts include the main surface, with identical positions welded. The ears and knot now share the continuous head and neck surface. The head material accounts for 15,226 master triangles and 2,094 triangles on the far mesh.

Each set embeds quality 95 JPEG base colour, +Y tangent normal and RGB occlusion, roughness and metalness. Master charts have 20 px minimum clearance. The bake used a 635,280 triangle surface.

## Preservation and fit

`unchanged.py` matched the original body at all triangle corners on both meshes, including positions, normals, UVs, joints and weights. The 24,654 master body triangles and 6,896 far body triangles are unchanged. The three master body images and the decoded body regions of the three far maps match the originals.

`neckcheck.py` verified coincident positions and equal weights across the collar (36 vertices on the master and 18 on the far mesh). Across 1,551 keyed poses, no nonadjacent triangles crossed in the 1,755 triangles tested around the throat and jaw. The most compressed triangle retained 15.7% of its rest area in `out-side`.

The largest sampled inward distances were 15.1 mm for straps and webbing and 19.981 mm for the pale band, both in `out-front`. The rest check found 0 master triangle centres within 4 mm of another similarly oriented shell. These checks sample the geometry and keyed poses.

## Limitations

Fine wisps are painted into the hairline, so they stay against the skin in profile. The far mesh softens the eyelids. I inspected one frame per action with a temporary rifle attached to `hold.R`. The stock crosses the torso in some non-rifle actions. Neither file includes the rifle.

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
