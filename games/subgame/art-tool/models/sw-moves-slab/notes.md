# Slab motions

One continuous mannequin, 3,754 triangles, 1 shell after welding UV splits, 1,879 unique positions. The 1024 × 1024 base colour JPEG, mesh attributes, weights and inverse binds match the supplied walk file. All 32 joints have linear keys. Root stays at the origin. The stone and sword appear only in the previews. The stone is attached directly to gripL.

## Playback checks at 30 fps

| Clip | Seconds | Keys per track | Slip mm | Body min z mm | Sword min z mm | Knees ° | Elbows ° | Peak °/frame local / world | End error mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| slab-down | 0.30 | 73 | 4.44 | -2.8 | 34.1 | 22.2–128.8 | 23.1–143.7 | 44.9 / 54.1 | 0.000 |
| slab-lie | 3.00 | 93 | 0.00 | -1.4 | 34.1 | 22.2–35.2 | 40.9–140.3 | 0.1 / 0.1 | 0.000 |
| slab-hit | 0.35 | 85 | 0.00 | -1.5 | 34.1 | 22.2–39.3 | 40.9–144.2 | 15.2 / 15.2 | 0.000 |
| slab-up | 0.30 | 73 | 5.86 | -3.5 | 31.0 | 21.9–127.2 | 34.4–141.4 | 45.3 / 55.1 | 0.000 |

Measured from the exported GLB every 1/16 frame and every 1/4 frame for breathing. Slip tracks planted heels and toes, then the toe during foot roll. No game travel. Negative heights are below the floor. Both ends of each transition match guard frame zero or slab-lie frame zero as specified, within 0.002° per joint.

The level slab ranges from 409.0 to 417.0 mm high over one breath, with under 0.001° tilt. The loop closes with identical poses and zero velocity on both sides. The blow lowers the top by 30.0 mm at 0.050 s. The checks found 0 unexpected contacts between the props and mannequin and 0 cloth bone crossings.

## Art review

The paving stone covers the head, neck and upper back. The 0.78 m stone leaves more of the legs visible from above than I wanted. Only the supplied sword was tested for clearance.
