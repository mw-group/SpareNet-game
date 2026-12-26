# The Paving

- 2,784 triangles across two closed shells. The continuous body uses 2,624 and the slab uses 160.
- One embedded 1024 × 1024 grayscale JPEG. The paving face occupies 400 × 400 pixels. UV coverage is 88.8% with a minimum gap of 8.49 pixels.
- 21 joints, up to three influences per vertex. The three 30 fps loops are `lies`, `stoops` and `trudge`. The nine-frame rise on the sheet blends the first two.
- The stone measures 1.24 × 1.24 × 0.15 m. Its highest corner stands at 1.91 m and the curled fingers reach 1.96 m. Prone, the walking surface stays level at 30 ± 4 mm. Horizontal toe drift during contact measured under 1 mm at 1.5 m/s.

The grip loosens slightly midway through a direct rise blend. The elbows look thinner than I'd like at full extension, and the rear shin highlights fade at 10 m.

Rebuild with `node blender.mjs make.py`, then `python3 sheet.py`. The two source paintings are `concept.png` and `portrait.png`.
