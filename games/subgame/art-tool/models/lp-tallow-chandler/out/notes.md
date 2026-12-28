# The Chandler

4,388 triangles at 3.95528 m tall, matching the reference height. The soles sit at zero.
One embedded 1024 × 1024 JPEG supplies both materials. The UV charts cover 85.7% of the atlas, with 12 pixels between charts.

7 loose shells after joining matching positions across mesh boundaries. The figure is continuous, with six separate flames. Counted by object there are 10 parts. The body and mantle have one each, and glow has two eye insets and six flames.

## File comparison

Both files have the same mesh names (body, glow, shell) and materials (wax, eyes_shine). The same 20 bones appear in the same order with identical rest transforms and inverse bind matrices.

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `jaw`, `flame`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`

All nine actions retain the original channel targets, interpolation, sample times and transform values. Durations run from the first sample to the last.

| Action | Reference (s) | Export (s) |
| --- | ---: | ---: |
| attack | 2.166667 | 2.166667 |
| charge | 0.750000 | 0.750000 |
| dazed | 3.000000 | 3.000000 |
| hit | 0.500000 | 0.500000 |
| idle | 4.000000 | 4.000000 |
| melt | 1.416667 | 1.416667 |
| rise | 1.583333 | 1.583333 |
| throw | 2.000000 | 2.000000 |
| walk | 2.083333 | 2.083333 |

## Limits

The robe, boots and beard can intersect in the compressed poses of melt and rise. I kept the original motion. The side curls and fingertips still look angular at very close range.
