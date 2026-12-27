# The High Pan · Stone frames

| File | Triangles | Shells | Max intrusion | Max outer error |
|---|---:|---:|---:|---:|
| sw-higharch.glb | 240 | 1 | 8.01 mm | 15.26 mm |
| sw-higharch-far.glb | 60 | 1 | 8.00 mm | 112.63 mm |
| sw-highblind.glb | 124 | 1 | 9.24 mm | 10.85 mm |
| sw-highblind-far.glb | 44 | 1 | 6.00 mm | 98.45 mm |
| sw-highround.glb | 300 | 1 | 8.97 mm | 19.40 mm |
| sw-highround-far.glb | 84 | 1 | 7.00 mm | 95.11 mm |

Each file contains one 1024 × 1024 JPEG. All six embedded images match the 356,092 bytes of `refs/high.jpg` exactly. The SHA-256 of each is

`24b8af15616a9b15099ad3a07f857b1eed735b364c49f3474986160fd7b48fb8`

I checked the exported triangles after welding coincident positions across UV and normal seams. Both through frames are watertight. The blind arch is intentionally open against the wall. The rear view shows just the returns. Maximum UV stretch is 1.479×.

The 1600 px sheet uses emission renders of reimported GLBs. The hall uses `white.jpg` at 0.795 linear strength to keep the plaster slightly darker than the stone. The blocked area is a third darker in display value. Only the hall has a floor, scale figure and ceiling.

## What still shows

At 45 m I can still see corners and a change in joint spacing, especially on the window at an angle. I kept the opening clear and stayed within the triangle caps. The far outer profiles exceed the 20 mm target. The fixed atlas also repeats a few strokes.

Run `sh rebuild.sh` from the project directory to rebuild the set and repeat the checks.
