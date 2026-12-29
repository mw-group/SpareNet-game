# Vault crew · Lead

| File | Triangles | Loose shells | Maps |
| --- | ---: | ---: | --- |
| cv-rob-1.glb | 37,613 | 141 | body and head, each 4096 × 4096 |
| cv-rob-1-far.glb | 8,939 | 141 | body, 1024 × 1024 |

Shells are connected components before the exporter splits UV seams. The jacket, sleeves and trousers form one surface. Most separate pieces are hair locks, hardware and webbing. Each set contains base colour, tangent normal (+Y) and packed occlusion, roughness and metalness in RGB. All are embedded JPEG at quality 95.

## Review

I checked a sample pose from every action with a temporary rifle at hold.R. The sheet uses the prop in the firing, reload and standing views. The GLBs contain only the character. The rifle crosses the figure in some clips intended for other activities.

The coat can pull tight in deep crouches. Hair locks can look regular at the nape. The master passed a 4 mm rest-pose check along the normals from triangle centres to other shells facing the same way (normal dot product above 0.93). This check does not cover every point. Intersections and buried surfaces may remain around the hair, scarf and hardware.

I tested strap, webbing and welt vertices against the jacket and shoulder surface at 60 fps across 3,054 frames. Maximum inward distances along the nearest surface normal were 12.53 mm, 4.03 mm and 11.97 mm respectively. This test covers those panels only. Run `node blender.mjs make.py -- cached clearance` to repeat it.

## Rig comparison

verify.py read both exported GLBs and refs/cv-moves.glb. All 40 bone names, parent links, rest transforms and inverse bind matrices match in both files. The far mesh has no animations. The master matches all 42 action names and lengths, including the two zero-duration aim poses. Channel targets, key times and values also match.

| Action | Reference seconds | Master seconds |
| --- | ---: | ---: |
| idle | 3.200000 | 3.200000 |
| walk-f | 0.800000 | 0.800000 |
| walk-b | 0.800000 | 0.800000 |
| walk-l | 0.533333 | 0.533333 |
| walk-r | 0.533333 | 0.533333 |
| run-f | 0.533333 | 0.533333 |
| run-b | 0.533333 | 0.533333 |
| run-l | 0.533333 | 0.533333 |
| run-r | 0.533333 | 0.533333 |
| crouch | 3.000000 | 3.000000 |
| crouch-f | 0.733333 | 0.733333 |
| crouch-b | 0.733333 | 0.733333 |
| crouch-l | 0.533333 | 0.533333 |
| crouch-r | 0.533333 | 0.533333 |
| jump | 0.350000 | 0.350000 |
| air | 0.800000 | 0.800000 |
| land | 0.300000 | 0.300000 |
| ladder | 1.200000 | 1.200000 |
| rifle-hold | 2.000000 | 2.000000 |
| rifle-fire | 0.150000 | 0.150000 |
| rifle-reload | 2.400000 | 2.400000 |
| pistol-hold | 2.000000 | 2.000000 |
| pistol-fire | 0.150000 | 0.150000 |
| pistol-reload | 1.900000 | 1.900000 |
| knife-hold | 2.000000 | 2.000000 |
| knife-cut | 0.450000 | 0.450000 |
| throw | 0.600000 | 0.600000 |
| carry-low | 0.533333 | 0.533333 |
| draw | 0.500000 | 0.500000 |
| aim-up | 0.000000 | 0.000000 |
| aim-down | 0.000000 | 0.000000 |
| work | 2.000000 | 2.000000 |
| hit-front | 0.350000 | 0.350000 |
| hit-back | 0.350000 | 0.350000 |
| out-front | 1.433333 | 1.433333 |
| out-back | 1.533333 | 1.533333 |
| out-side | 1.400000 | 1.400000 |
| out-crouch | 1.266667 | 1.266667 |
| glad | 2.500000 | 2.500000 |
| lost | 2.500000 | 2.500000 |
| stand-1 | 4.000000 | 4.000000 |
| stand-2 | 4.000000 | 4.000000 |

## Rebuild

Run `node blender.mjs make.py` in the model directory. The imagegen sources and prompts live in `paint/`. The lower rows show run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1, in that order. Use `node blender.mjs make.py -- cached poses` for the motion contact sheets and `node blender.mjs make.py -- reload` for a separate reimport check.
