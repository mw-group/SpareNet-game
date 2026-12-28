# Bakery football team · Fish 0

The `body` mesh has **3,780 triangles**, one connected shell and no open edges. The soles sit at zero and the height is 1.694425 m, matching the full reference span. The `wax` material uses one embedded **1024 × 1024 JPEG** for base colour. Its 44 islands cover 64.0% of the atlas with 9.97 px minimum spacing. The skin uses at most 2 influences per vertex.

The painted smile stays fixed during `sad`. The shoulders narrow in full dives. The apron bunches in high kicks and slides, and the cloth can intersect at the knees and underarms in tight poses such as `fall` and `hold`.

## Comparison of the two GLBs

Both files have one mesh named `body`, one material named `wax` and the same 18 bones on `fish0`. The hierarchy, rest transforms, inverse bind matrices and all 17 sampled actions match. The original timing and transform buffers are byte-identical.

**Bones in skin order**

`root`, `hips`, `spine`, `chest`, `neck`, `head`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `footL`, `legR`, `shinR`, `footR`

Both files start their clips at 1/24 s. Durations below use the last sample minus the first. The final column gives the end time used by players that count from zero.

| Motion | Reference (s) | New (s) | End in both (s) |
|---|---:|---:|---:|
| catch | 0.166667 | 0.166667 | 0.208333 |
| cheer | 1.250000 | 1.250000 | 1.291667 |
| diveL | 1.333333 | 1.333333 | 1.375000 |
| diveR | 1.333333 | 1.333333 | 1.375000 |
| draw | 0.250000 | 0.250000 | 0.291667 |
| fall | 1.083333 | 1.083333 | 1.125000 |
| hold | 2.750000 | 2.750000 | 2.791667 |
| idle | 3.000000 | 3.000000 | 3.041667 |
| kick | 0.500000 | 0.500000 | 0.541667 |
| pass | 0.416667 | 0.416667 | 0.458333 |
| ready | 2.250000 | 2.250000 | 2.291667 |
| run | 0.666667 | 0.666667 | 0.708333 |
| sad | 3.750000 | 3.750000 | 3.791667 |
| slide | 0.916667 | 0.916667 | 0.958333 |
| sprint | 0.500000 | 0.500000 | 0.541667 |
| step | 0.583333 | 0.583333 | 0.625000 |
| throw | 0.583333 | 0.583333 | 0.625000 |
