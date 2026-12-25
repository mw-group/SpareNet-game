# Orlo · Keeper of the bog lamps

- 3,500 triangles, 439,500 bytes, 2.08 m including the pole.
- One 1024 × 1024 base colour JPEG of 256,880 bytes. The 33 UV islands have at least 10 pixels of padding between them.
- Two closed shells in one mesh before UV splits. Orlo is continuous from cap to soles. The 36 mm shaft follows the reference pole and stays on `root`.
- All 18 bones, inverse binds and sampled motion data match the reference. The loops run for 4 s in `idle`, 2.75 s in `talk` and 1.25 s in `wave`.

The fingertips and swept hair still look angular up close. The cape creases sharply when the arm lifts in the wave.

The sheet hides the pole for the profile and portrait. Rebuild with `node blender.mjs make.py`.
