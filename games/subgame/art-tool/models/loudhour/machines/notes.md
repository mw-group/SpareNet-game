# Grey Army machines

Open `test.html` offline. It plays at 3× with the supplied 57 px Rosa. Use **全部连播** for a tour, Space to pause and the arrow keys to step. **逐层合成** draws the separate parts. **转轴与挂点** shows yellow pivots, orange launch points and teal crew positions.

The PNGs are at 1×. The 400 complete frames occupy the first cells in each atlas. Shared layer cells follow. Each machine and its piece strip use the same cell dimensions. Extra transparent space accommodates flight, recoil, the lowered rope and flying debris. The eight rows in `sheet.png` follow manifest order.

In `frames.json`, indices start at zero and run across each row. Coordinates are pixels from the cell's upper left. Draw the complete frame using `cell`, or draw `layers` in order with each layer cell shifted by its `offset`. The listed pivots and attachments are already in the final frame coordinates. Submerged joints stop at the waterline. Each piece has its own cell, center pivot and source position.

The tank, commander and Rosa use adapted pixels from the supplied sheets. I measured 6× in the foes sheet and 5× in the cast. The built-in image tool supplied a pose study. The grid drawings, shading, poses and shared effects are in Python. The half-track has a driver and five riders. The walker turns through to the right. The game supplies world movement and continues projectiles after release.

Run `python3 build.py` and `python3 verify.py` from the parent folder. Optional checks are `python3 review.py` for enlarged proofs and `node check_viewer.cjs` for the viewer controls. Headless Chrome exited before rendering here, so the viewer check uses recorded canvas calls.
