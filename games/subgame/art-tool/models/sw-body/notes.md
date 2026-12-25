# Sword motion study

3,942 triangles across two closed shells. The body has 3,754 triangles and the sword has 188. One opaque material uses a single embedded 1024 × 1024 JPEG. The 25 UV islands have a minimum gap of 12.4 pixels. The Blender rest meshes passed the 4 mm proximity, self-intersection and UV overlap checks.

## Motion checks

The table covers the exported GLB at every 30 fps frame and all extra keys. Slip measures the greatest horizontal drift of a sole vertex within 9 mm of the ground at both samples, after subtracting 5 m/s backwards for the run. Depth includes the sword. Turns are local bone rotations per 30 fps interval.

| Action | Seconds | Keys | Slip mm | Depth mm | Knee ° | Elbow ° | Peak turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| ready | 3.00 | 93 | 0.0 | 0.0 | 48.3–58.1 | 72.4–123.5 | 0.6 |
| run | 0.64 | 99 | 6.3 | 3.8 | 12.8–121.4 | 54.1–136.8 | 37.0 |
| roll | 0.70 | 85 | 2.1 | 0.0 | 53.1–148.5 | 4.4–140.4 | 66.0 |
| light | 0.90 | 33 | 0.6 | 0.0 | 36.0–77.5 | 43.9–128.5 | 57.2 |
| heavy | 1.40 | 50 | 3.7 | 1.3 | 7.2–77.0 | 40.0–140.0 | 69.1 |
| hurt | 0.50 | 16 | 0.0 | 0.0 | 31.3–71.2 | 45.1–128.8 | 33.3 |

All bends stayed positive. Outside the roll and strikes, the largest turn was 56.1°. The deepest point at additional halfway samples was 3.4 mm below the floor. The root stayed fixed. All four single actions open and close in the first ready pose.

Ready loop closure is 0.000 mm with 0.0001 m/s maximum joint velocity difference across the seam. Run loop closure is 0.000 mm with 0.0004 m/s maximum joint velocity difference across the seam. The run ends at frame 19.2. The engine supplies travel, including 3.6 m for the roll.

The estimated centre of mass stayed inside the foot contact hull at all 194 double-support keys, with 0.6 mm minimum margin. This estimate assumes a 75 kg adult and a 1.2 kg sword. Single-foot steps and the dive are dynamic transfers.

The heavy cut stops 11.9 cm above the floor. From frames 6 through 32 the free hand stays within 0.01 mm of its grip target. No blade intersections were found at the baked keys.

## Remaining limitation

The folded thighs compress against the pelvis in the roll. The closed hands read clearly at game distance but have only a broad thumb and knuckle shape.

## Rebuild

Run `node blender.mjs make.py -- test`, then `python3 deliver.py`. The latter reads the GLB and renders the sheet with the embedded colour texture using an unlit CPU rasterizer. The first three rounds of multi-view strips are in `tmp/v1`, `tmp/v2` and `tmp/v3`. The final set in `tmp/final` includes the blade and pelvis paths.
