# The Strong One · cv-rob-3

| Export | Triangles | Connected shells | Embedded textures |
| --- | ---: | ---: | --- |
| Main | 38,820 | 59 | body and head, 4096 × 4096 each |
| Far | 8,951 | 59 | one combined 1024 × 1024 atlas |

Both use base color, tangent normal (+Y), and occlusion, roughness and metallic in RGB. All nine JPEGs match the quality 95 quantization tables. Shell counts weld coincident vertices across material and UV seams. The main shell runs from the soles through the hands to the crown. Individual laces, hardware, rope coils and sewn details contribute to the count.

The bind figure stands 1.900 m in the main export. Both files use the same uniform scale on `root`. The rifle is a fitting prop for the sheet and motion review only.

## Rig check

`verify.py` read the final GLBs against `refs/cv-moves.glb`. All 40 joint names match in order in both files. Parent links and inverse bind matrices match. All 42 action names and durations match in the main export, with zero difference in every sampler time and value. The far export has no actions.

The two aim clips are single poses. The sheet shows run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.

## Remaining limitations

I sampled every action with a rifle at `hold.R`. The shared motion brings the arms across the rope. The signed distance estimate across 363 sampled poses reached 19.5 mm of rope penetration. No sampled rope vertex exceeded 20 mm. This check covers the main coils at sampled times. It cannot rule out every intermediate contact. The beard edge and finger bends are the weakest areas up close. I have not verified a universal 4 mm surface gap or removed every covered triangle at moving attachments.

## Duration comparison

| Clip | Reference seconds | Main seconds |
| --- | ---: | ---: |
| idle | 3.2000 | 3.2000 |
| walk-f | 0.8000 | 0.8000 |
| walk-b | 0.8000 | 0.8000 |
| walk-l | 0.5333 | 0.5333 |
| walk-r | 0.5333 | 0.5333 |
| run-f | 0.5333 | 0.5333 |
| run-b | 0.5333 | 0.5333 |
| run-l | 0.5333 | 0.5333 |
| run-r | 0.5333 | 0.5333 |
| crouch | 3.0000 | 3.0000 |
| crouch-f | 0.7333 | 0.7333 |
| crouch-b | 0.7333 | 0.7333 |
| crouch-l | 0.5333 | 0.5333 |
| crouch-r | 0.5333 | 0.5333 |
| jump | 0.3500 | 0.3500 |
| air | 0.8000 | 0.8000 |
| land | 0.3000 | 0.3000 |
| ladder | 1.2000 | 1.2000 |
| rifle-hold | 2.0000 | 2.0000 |
| rifle-fire | 0.1500 | 0.1500 |
| rifle-reload | 2.4000 | 2.4000 |
| pistol-hold | 2.0000 | 2.0000 |
| pistol-fire | 0.1500 | 0.1500 |
| pistol-reload | 1.9000 | 1.9000 |
| knife-hold | 2.0000 | 2.0000 |
| knife-cut | 0.4500 | 0.4500 |
| throw | 0.6000 | 0.6000 |
| carry-low | 0.5333 | 0.5333 |
| draw | 0.5000 | 0.5000 |
| aim-up | 0.0000 | 0.0000 |
| aim-down | 0.0000 | 0.0000 |
| work | 2.0000 | 2.0000 |
| hit-front | 0.3500 | 0.3500 |
| hit-back | 0.3500 | 0.3500 |
| out-front | 1.4333 | 1.4333 |
| out-back | 1.5333 | 1.5333 |
| out-side | 1.4000 | 1.4000 |
| out-crouch | 1.2667 | 1.2667 |
| glad | 2.5000 | 2.5000 |
| lost | 2.5000 | 2.5000 |
| stand-1 | 4.0000 | 4.0000 |
| stand-2 | 4.0000 | 4.0000 |
