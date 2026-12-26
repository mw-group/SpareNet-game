# The Straightener · Body

5,628 triangles · one embedded 1024 × 1024 Base Color JPEG · 4 connected shells after welding UV seams (figure, staff, plumb line and ruler).

The accepted mesh, skin, materials, atlas, hierarchy and rest transforms are unchanged. The first 669,092 bytes of the BIN chunk match the source exactly. Only the 16 requested animations are present.

## Playback checks

Reskinned all 1,192 samples including endpoints. Linear keys at 30 fps on all 36 bones. Maximum root displacement 0.000 mm. Pose joins, loop closure and one-frame velocity mismatch are all zero. Maximum baked joint error against IK is 0.0015 mm.

No game travel interval is specified. The retreat in both long looks uses two local steps each way. Slip is the largest range of a sole vertex per continuous plant. During the final roll onto the toes, the maximum movement between adjacent grounded samples is 0.116 mm.

| Take | Seconds | Sole slip mm | Lowest body mm | Lowest rule mm | Grip gap mm |
|---|---:|---:|---:|---:|---:|
| brace | 2.60 | 0.001 | 0.00 | -0.64 | 0.34 |
| up-brace2 | 2.60 | 0.001 | 0.00 | -0.19 | 0.34 |
| stand | 3.40 | 0.001 | 0.00 | 0.00 | 0.34 |
| look1 | 4.10 | 0.000 | 0.00 | 0.00 | 0.34 |
| look2 | 2.60 | 0.000 | 0.00 | 0.00 | 0.34 |
| look3 | 1.30 | 0.000 | 0.00 | 0.00 | 0.34 |
| up-look1 | 4.10 | 0.000 | 0.00 | 0.00 | 0.34 |
| up-look2 | 2.60 | 0.000 | 0.00 | 0.00 | 0.34 |
| up-look3 | 1.30 | 0.000 | 0.00 | 0.00 | 0.34 |
| hurt | 0.50 | 0.000 | 0.00 | 0.00 | 0.34 |
| up-hurt | 0.50 | 0.001 | 0.00 | 0.00 | 0.34 |
| open | 3.00 | 0.001 | -0.26 | 0.00 | 4.26 |
| killed | 1.80 | 0.000 | 0.00 | 0.00 | 4.26 |
| rise | 1.40 | 0.001 | -0.27 | 0.00 | 4.26 |
| up-rise | 1.40 | 0.001 | -0.28 | 0.00 | 4.26 |
| die | 6.00 | 0.000 | -4.22 | -0.00 | 3.04 |

Also sampled 1,302 extra poses at subframe keys and halfway between every pair of keys. Worst values were 2.62 mm sole displacement, 4.88 mm lateral grip error, 4.22 mm body penetration below ground and 0.61 mm ruler penetration.

Grip gap measures the nearest hand vertex to the bevelled ruler during each hold, including the light fingertip contact in the kneel. The maximum wrist target error for a full grip is 0.0006 mm. The ruler is rigid throughout.

- `brace` holds 12.0° to 12.6° away, then leans 35.0° into the hit. Peak elbow speed 23.31 m/s between frames 28.25 and 28.5, centred at 0.946 s.
- `up-brace2` holds 12.0° to 12.6° away, then leans 35.0° into the hit. Peak elbow speed 23.33 m/s between frames 28.25 and 28.5, centred at 0.946 s.

Knee flexion 3.6–146.0°, elbow flexion 10.3–133.3°, wrist deflection up to 89.1°. Both IK chains use a fixed bend side. The knee hinge sign stays positive. Across all frames the triangle checks found zero limb crossings through the trunk.

In `open`, the breast is 1.300 m high and 0.999 m forward. Knee and supporting hand clear the floor by 1.8 and 0.9 mm. In `die`, the fallen ruler ends 0.0° from parallel to the forward axis.

## Limitations

The painted lips have no independent rig control. The spoken beats use small chin movements. The coat lining intersects the legs in deep folds, and there is local pinching at the cuffs and collar. The needle is an off-screen sightline high on his right.
