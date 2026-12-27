# The Traveller

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
| coat-head | 1,344 | 1 |
| coat-body | 2,640 | 5 |
| coat-arms | 836 | 2 |
| coat-legs | 1,164 | 1 |
| **Total** | **5,984** | **9** |

One 768 × 768 unlit JPEG. 24 UV islands use 89.4% of the atlas with 8 px gutters. Each of the four turned-out pockets forms its own shell. Both upper sleeves and the vent linings join the coat.

The original face, fists, 32 joints and inverse binds are preserved. No embedded clips. All 16 equipment combinations fit at rest. The sheet uses charcoal behind the black silhouettes in the dark column. The flask in two motion views is a separate game prop.

## Fit

All 190 clips, eight samples each. Maximum edge stretch was 1.990×. The flask and its cord cleared. The left sleeve extends up to 23.2 mm from the old one. A 56 cm shield proxy cleared the brim in guard poses. The actual shield was unavailable. If the sword stays equipped through push, sit-down or climb-off, it can cross the hat or hem.

| Estimated peak overlap | mm |
| --- | ---: |
| Leg and coat | 38.6 |
| Upper arm and trunk | 37.7 |
| Forearm and trunk | 35.0 |
| Head or hat and upper body | 39.6 |
| Brim and sleeves | 39.2 |

The sleeve join is still visible at some angles. The tightest poses exceed the original 20 mm target. Leg overlap peaks at 31.3 mm in run and 10.0 mm in heavy. The standard roll clears the floor by 2.3 mm.

The rigid brim clips the floor in 27 samples. It reaches 64.8 mm below the floor in roll-heavy and 98.2 mm in slab-hit. Trimming another 20 mm would still leave contact, so I kept the wide disc.

Rebuild with `python3 make.py`. `tmp/samples.csv` records nearest-surface estimates at intersecting triangles.
