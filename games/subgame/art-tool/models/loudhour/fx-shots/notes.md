# Shots and hits

102 sheets at native size. Run `python3 build.py` from the project folder with Pillow and NumPy. Open `test.html` locally. Select a tile to step through frames. 四人混战 plays the four-player demo. The preview repeats one-shots for inspection.

In `effects.json`, look up an ID under `effects`. Columns advance in time (`ms` per column). Rows start right and turn clockwise. Both `cell` and the top-left-relative `anchor` use native pixels. Place the anchor at the muzzle, projectile centre, contact point or surface. The flame starts at its base. Join laser segments with the row’s `step_xy` offset, 24 pixels on axis or 17 on each diagonal axis. The middle closes on release.

The overview pairs normal and strengthened animations, then throws, enemy fire and surface hits. Soft hits use fabric and dust. Yellow stripes and `shootable` mark interceptable enemy ordnance. The harbour and the scale figures in the viewer come from the supplied references. The sprites contain effects only. The built-in image tool supplied the fire study in `review/study.png`. Its prompt is in `review/study.txt`. The Python files hold the pixel shapes, positions and timing.

The 2,152 cells passed the grid and palette checks. The optional `python3 preview_check.py` runs the embedded viewer logic with Node and records battle frames. Headless Chrome exited at launch here, so browser layout remains unverified.
