# Swallower of Weights · Light

The GLB contains the 12 new actions at 30 fps. Every joint has linear keys. Root translation stays at zero. The meshes, skin, rest transforms, material and embedded 1024 × 1024 JPEG match the source. The binary prefix through the last index buffer is identical.

| Mesh | Triangles | Closed shells including body | Loose shells |
|---|---:|---:|---:|
| heavy | 6,796 | 13 | 12 |
| light | 5,960 | 13 | 12 |

Total 12,756 triangles. Shells counted after welding UV splits by position. Only `light` was used to judge motion.

## Playback checks

Read back the runtime TRS keys and inverse binds at 2,985 times, every quarter frame plus all exact keys. Maximum matrix error against the rig was 5.8e-06. Maximum error at the float, seated and combo joins was 6.3e-07. The two cuts use 0.72 s of slap and 0.67 s of slap2. The 1.05 s slap ends at frame 31.5.

Fly closes within 0.0000 mm in position and 0.0076 mm/s in one-frame velocity across all light vertices. Forward travel is external.

The floor is 1.1 m below the origin during flight. I used zero for open, killed, rise, die and drop from 1.75 s. All STEP intervals are airborne. Minimum heights use the stated lift only, with no extra height assumed for the jump.

| Clip | Length (s) | Lowest point (mm) | Lowest foot (mm) | Limb / trunk overlaps |
|---|---:|---:|---:|---:|
| fly | 1.60 | 926.2 | 926.2 | 0 |
| swoop | 2.20 | 106.6 | 1218.3 | 0 |
| drop | 3.90 | 2.0 | 13.5 | 0 |
| slap | 1.05 | 71.2 | 71.2 | 0 |
| slap2 | 1.00 | 71.2 | 71.2 | 0 |
| slap3 | 2.30 | 191.3 | 191.3 | 0 |
| billow | 2.20 | 100.4 | 338.2 | 0 |
| hurt | 0.50 | 989.4 | 989.4 | 0 |
| open | 2.20 | 0.5 | 0.5 | 0 |
| killed | 1.60 | -0.6 | 0.5 | 0 |
| rise | 1.20 | 0.5 | 0.5 | 0 |
| die | 5.00 | -1.9 | -1.9 | 0 |

Applied the prescribed forward travel before checking contact. Maximum displacement of vertices within 25 mm of the floor at the start of each plant was 0.000 mm in open (frames 36–66), 0.000 mm in killed (frames 0–48), 0.000 mm in rise (frames 0–6), 0.338 mm in die (frames 26–107). The feet roll free when he tips onto his side.

Signed bend was 18.5° to 118.7° at the elbows and 20.3° to 133.2° at the knees. Positive is the bind bend direction. The overlap test compares the main torso, neck and head triangles with the limbs beyond the hip and shoulder junctions. It excludes shared vertices, hanging skin and accessories.

The right hand averaged 1.100 m above the floor during the pat at frame 80.

## Peak striking speeds

Measured at the base of the fingers or the chest pivot for drop. Times mark arrival at the end of the fastest quarter-frame interval. Speeds include horizontal game travel. The vertical game trajectory is unspecified and excluded.

| Clip | Part | HIT (s) | Peak (s) | m/s |
|---|---|---:|---:|---:|
| swoop | left hand | 0.85–1.15 | 0.9417 | 68.1 |
| swoop | right hand | 0.85–1.15 | 0.9583 | 66.7 |
| drop | chest | 1.75–1.88 | 1.7500 | 29.2 |
| slap | right hand | 0.55–0.70 | 0.6333 | 112.7 |
| slap2 | left hand | 0.50–0.65 | 0.5833 | 112.7 |
| slap3 | left hand | 0.85–1.00 | 0.9417 | 70.0 |
| slap3 | right hand | 0.85–1.00 | 0.9583 | 66.3 |
| billow | left hand | 0.90–1.15 | 0.9500 | 167.6 |
| billow | right hand | 0.90–1.15 | 0.9750 | 139.2 |

## Art review

I used front, side and elevated player views plus black warning silhouettes. The last few frames of the side roll are the least natural to my eye. The long sleeve stays stiffer than the hand as it comes to rest.

Rebuild with `node blender.mjs make.py`. The Blender actions and additional review strips are in `tmp/`.
