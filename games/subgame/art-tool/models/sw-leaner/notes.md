# The Leaner

2,988 triangles · 1 connected shell after joining UV splits · 1 embedded 1024 × 1024 JPEG · unlit

The flat right shoulder carries the broad white patch. I kept the broken light on the hips and shins subdued. At 10 m on black, the dark fingertips are still the hardest part to read.

## Byte check

Only JPEG buffer view 6 changed. The GLB remains 683,016 bytes. All 197,875 bytes outside the JPEG matched exactly, including the header, JSON, mesh, UVs, skin and both motions.

SHA-256 of those unchanged bytes, skipping offsets 143024 through 628164 inclusive

`d9158e0d2c096ee55a433c6ed8f4d71222bb102d4267c0aa29cf577554075675`

Run `python3 -B repaint.py --verify` to compare all 62 buffer views and verify the original file hash using the saved JPEG. Run `python3 -B repaint.py` to repeat the repaint and render the sheet from the written GLB.
