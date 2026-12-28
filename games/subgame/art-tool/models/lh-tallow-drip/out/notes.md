# Drip

3,200 triangles · 1024 × 1024 JPEG · one shared base color texture · 3 weights at most.

The UVs cover 84.2% of the atlas with at least 11 pixels between islands.

Three shells after welding UV seams within each mesh. The continuous `body` has two socket openings. The two `glow` disks share those rims exactly, with no faces behind them. Together they form one closed surface.

## GLB comparison

Read both files after export. Both measure 1.777055 m tall. Meshes `body` and `glow` and materials `wax` and `eyes_shine` match. All 20 bone names, node transforms and inverse bind matrices match.

root, hips, spine, chest, neck, head, jaw, flame, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR.

All six action names, sample times, values and interpolation modes match. Durations measure first to last sample. The original first sample is at 1/24 second in both files.

| Motion | Original (s) | New (s) | Last time in both (s) |
|---|---:|---:|---:|
| attack | 1.083333 | 1.083333 | 1.125000 |
| hit | 0.500000 | 0.500000 | 0.541667 |
| idle | 2.250000 | 2.250000 | 2.291667 |
| melt | 1.416667 | 1.416667 | 1.458333 |
| rise | 1.583333 | 1.583333 | 1.625000 |
| walk | 0.750000 | 0.750000 | 0.791667 |

## Limits

The shoulders narrow at the peak of the attack. The legs and boots intersect in the deep crouch of melt and rise as the original rig crosses and flattens them.
