# The Planted · motion checks

The new GLB contains only the ten requested actions. One mesh, **2,977 triangles**, 49 connected shells before UV splits (one continuous body and 48 loose pieces), one 1024 × 1024 JPEG, one unlit material, 21 joints. The first 719,412 bytes of the BIN chunk match the source, including geometry, normals, UVs, weights, image and inverse binds. All node definitions and the rest hierarchy match.

## Playback

30 fps, linear channels on every joint. Checked all 679 integer poses and all additional samples, 882 in total. Positions use metres in Blender axes. Floor columns give the lowest vertex in mm. The second excludes the earth and its attached load. Bend is the maximum change of direction at either elbow or wrist, with 0° straight.

| Motion | Seconds | Samples | Whole skin | Arms, head, grass | Bend | Arm through trunk |
|---|---:|---:|---:|---:|---:|---:|
| notice | 1.20 | 39 | -14.0 | -1.0 | 55.8° | 0 |
| mows | 3.10 | 158 | -14.0 | -3.5 | 74.6° | 0 |
| mows2 | 3.10 | 158 | -14.0 | -3.7 | 72.6° | 0 |
| beats | 2.10 | 95 | -14.0 | -1.0 | 96.3° | 0 |
| settles | 3.60 | 119 | -342.5 | -12.1 | 96.6° | 0 |
| hurt | 0.50 | 31 | -14.0 | -1.9 | 56.4° | 0 |
| open | 2.20 | 69 | -14.0 | -3.0 | 55.9° | 0 |
| killed | 1.60 | 60 | -14.0 | 1.0 | 36.8° | 0 |
| rise | 1.30 | 42 | -14.0 | -1.0 | 60.3° | 0 |
| die | 3.60 | 111 | -205.6 | -1.2 | 55.8° | 0 |

- No steps or feet. Maximum root travel 0.0000 mm. The 289 split vertices weighted fully to root slip 0.0000 mm, with zero game travel.
- Stands joins and open → killed → rise agree within 0.0000 mm per axis. The first and last half-frame of every clip are stationary, giving zero speed difference. The ending poses of settles, open, killed and die are held.
- All arm segments from shoulder socket to knuckle retain their lengths within 0.04 mm. Minimum joint rotation determinant 1.00000, no quaternion sign jumps. Blender triangle tests found no arm crossing the trunk or head, the opposite arm or itself. Tests omit adjacent triangles sharing a vertex. Local contacts with slings, the shoulder stone and hanging leaves remain in folded poses.
- Maximum per-axis difference from the IK skin was 0.019 mm in Blender and 0.019 mm in the decoded GLB.

## Strikes

Peak uses the mean position of the skinned finger vertices over consecutive samples, timed at the interval midpoint. Wrist uses the hand bone origin. Reach uses the furthest finger vertex in the horizontal plane. Sweep angles run from the working side towards the opposite side.

| Blow | Peak | Speed | Wrist peak | Path |
|---|---:|---:|---:|---|
| mows R | 1.652 s | 41.18 m/s | 1.646 s | 110.0° to -80.2°, front at 1.649 s, reach 3.400 m, fingers ≤ 0.393 m, elbows ≤ 0.372 m |
| mows2 L | 1.657 s | 44.91 m/s | 1.657 s | 109.9° to -80.2°, front at 1.654 s, reach 3.401 m, fingers ≤ 0.387 m, elbows ≤ 0.324 m |
| beats R | 1.063 s | 46.01 m/s | 1.070 s | 3.300 m high in hold, palm centre 1.697 m forward on landing |
| beats L | 1.070 s | 43.20 m/s | 1.070 s | 3.299 m high in hold, palm centre 1.703 m forward on landing |

## Limits

- The specific ending of die takes precedence over the general trunk lock. Drops from stands measure 0.450 m in settles and 0.300 m in die. The lower earth, wraps and stones sink below the 15 mm limit in those two clips. Some are bound directly to trunk. The edge of the soil and grass stays anchored. Proofs cut at ground level.
- The two back stones and bands share their weights with the body. The back twists and the load slumps together. Independent rolling and strap release would require a rig change. The prop stone and sword stay outside the GLB. Loose soil falling from the hands would need an in-game effect.
- At close range the bent shoulder and some long grass blades still compress sharply. I would give those blades another joint if the rig changed.

Rebuild with `node blender.mjs make.py`. The full front, profile and over-the-shoulder strips are in `tmp/final-<motion>.jpg`.
