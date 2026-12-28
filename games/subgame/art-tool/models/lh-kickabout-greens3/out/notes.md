# Greens 3

The player stands 1.624822 m tall. The welded surface has 1,900 vertices, 3,796 triangles and 1 connected shell. The brim, ears, fingers and carrot flow into the same surface. The shortest edge measures 8.06 mm.

One 1024 × 1024 JPEG supplies the base colour for `wax`. The UV charts cover 85.3% of the atlas with 12 px between packed rectangles. Each vertex has at most 3 bone weights.

## File comparison

I read both GLBs after export. Both have the single mesh `body` and the same 18 bones. The hierarchy, rest transforms, inverse bind matrices and every sampled animation channel match exactly, including timing and interpolation.

root, hips, spine, chest, neck, head, armL, foreL, handL, armR, foreR, handR, legL, shinL, footL, legR, shinR, footR

| Motion in both files | Original seconds | Delivered seconds |
| --- | ---: | ---: |
| cheer | 1.250000 | 1.250000 |
| draw | 0.250000 | 0.250000 |
| fall | 1.083333 | 1.083333 |
| idle | 3.000000 | 3.000000 |
| kick | 0.500000 | 0.500000 |
| pass | 0.416667 | 0.416667 |
| run | 0.666667 | 0.666667 |
| sad | 3.750000 | 3.750000 |
| slide | 0.916667 | 0.916667 |
| sprint | 0.500000 | 0.500000 |

Durations run from the first sample at 1/24 s to the last sample. The original animation time offsets are preserved.

I reimported the export and checked all 306 frames at 24 fps. The UV seams stayed joined. The check found 0 intersections between triangles without shared vertices.

## What I would improve

The sleeves narrow when both arms twist up in the cheer. The pocket bends more sharply than heavy canvas would during the highest kick.

## Rebuild

Run `node blender.mjs make.py` in the project directory. The original turnaround in `concept.png` supplies painted face, hair and tie details. I used the built-in image tool for the concept. Its prompt is saved in `concept-prompt.txt`.
