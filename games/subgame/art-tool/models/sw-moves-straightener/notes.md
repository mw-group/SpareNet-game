# The Straightener · the ruler

5,628 triangles (5,568 body, 60 ruler). One embedded unlit 1024 × 1024 JPEG. 4 welded shells across the two meshes, comprising the figure, back staff, plumb line with weight and ruler.

Eleven actions at 30 fps with linear samples for all 36 bones. The source nodes, rest transforms, skins, materials and binary data through the last mesh buffer match `refs/sw-straightener.glb` exactly. Only the new actions are present.

## Export checks

Reconstructed 1,270 poses from the GLB, including every frame and extra samples during fast movement. No game translation interval was specified. The right boot steps out and returns locally, with the other boot pinned. Root displacement peaked at 0.0000 mm. Maximum reconstructed joint-position difference from the controls was 0.002 mm.

Slip is the largest bounding-box diagonal swept by any sole vertex during one plant. Floor columns give minimum height across all vertices, in mm. Grip measures the largest nearest hand-vertex to ruler-triangle distance for each hand in contact. Joint columns give maximum flexion in degrees. Cross counts limb versus trunk triangle contacts outside the shared sockets and pelvis. Bob gives maximum cord deflection from vertical in degrees.

| Action | Slip mm | Body floor mm | Rule floor mm | Grip mm | Knee ° | Elbow ° | Cross | Bob ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| notice | 0.002 | -0.001 | 0.000 | 0.336 | 34.2 | 98.9 | 0 | 3.3 |
| rule | 0.002 | -0.001 | 0.000 | 4.022 | 99.5 | 119.9 | 0 | 3.3 |
| rule2 | 0.002 | -0.001 | 0.000 | 4.022 | 93.8 | 117.6 | 0 | 3.3 |
| level | 0.002 | -0.001 | 0.000 | 0.336 | 100.8 | 95.3 | 0 | 4.4 |
| plumb | 0.001 | -0.001 | 0.000 | 0.340 | 76.3 | 125.2 | 0 | 3.4 |
| plumb-parried | 0.002 | -0.001 | 0.000 | 0.336 | 76.3 | 127.3 | 0 | 5.5 |
| up-rule2 | 0.002 | -0.001 | 0.000 | 4.022 | 97.3 | 129.2 | 0 | 3.3 |
| up-rule3 | 0.002 | -0.001 | 0.000 | 4.022 | 97.3 | 136.1 | 0 | 3.3 |
| up-level2 | 0.002 | -0.001 | 0.000 | 0.336 | 100.9 | 128.1 | 0 | 4.4 |
| up-plumb | 0.001 | -0.001 | 0.000 | 0.338 | 78.2 | 128.8 | 0 | 3.4 |
| up-plumb-parried | 0.002 | -0.001 | 0.000 | 0.336 | 78.2 | 122.2 | 0 | 5.5 |

Measured 0 knee or elbow reversals against the IK poles and 0 limb/trunk contacts. The tilt control is 9° left or 0° for `up-`, separate from forward flexion and swivel. Maximum tilt deviation was 0.0004°. The rigid 6.4 m ruler varied by at most 0.0027 mm in the reconstructed poses.

Midway between consecutive keys, the largest sole-vertex displacement from its pin was 7.08 mm and the largest maintained grip gap was 9.76 mm. Midpoints were reconstructed with linear translations and shortest-path quaternion interpolation.

The nine returning actions have a stationary sample on each side of the cut. Maximum component-vector residuals were 0 for the idle joins and 0 for the adjacent steps. Both parries start at their thrust's exact 0.88 s sample and end at idle. Their maximum entry residual was 0.

## Strikes

Peak speed uses the center of the distal end, measured over each pair of consecutive samples in the blow. The time is the end of the fastest interval. The floor stops are abrupt.

| Action | HIT s | Peak s | m/s |
|---|---:|---:|---:|
| rule | 1.50–1.60 | 1.500 | 200.51 |
| rule2 | 1.60–1.70 | 1.600 | 160.00 |
| rule2 | 2.05–2.15 | 2.050 | 63.62 |
| level | 1.00–1.32 | 1.067 | 88.78 |
| plumb | 0.80–0.98 | 0.900 | 41.51 |
| up-rule2 | 1.60–1.70 | 1.600 | 159.92 |
| up-rule2 | 2.05–2.15 | 2.050 | 64.83 |
| up-rule3 | 1.70–1.80 | 1.700 | 162.86 |
| up-rule3 | 2.15–2.25 | 2.150 | 66.40 |
| up-rule3 | 2.60–2.70 | 2.600 | 66.40 |
| up-level2 | 1.00–1.32 | 1.067 | 88.78 |
| up-plumb | 0.80–0.98 | 0.900 | 41.73 |

The first drop lands with the far end 9.50 m forward. The crossed strokes use 2.40 m lateral offsets and 30° diagonals. The mirrored sweeps lock at ±105° and stop at the opposite 28° with a 5.40 m radius. Both thrusts end 6.40 m forward at 1.20 m height.

## Art notes

The closed eye is painted into the accepted face. Head roll and sighting angle carry the squint. The knees and sleeves still clip the coat in deep folds, the collar compresses on turns and the bob can graze a sleeve. The 40° follow-ups vary in height, but the same diagonal still reads similarly across the combinations.
