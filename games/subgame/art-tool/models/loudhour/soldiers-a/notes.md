# Grey Army

Five left-facing atlases, 71 clips and 474 cells. Each atlas uses 20 visible colours from the supplied palette. The floor lies below row 99. Register every 128 × 112 cell at (64, 100).

- Read `frames.json` in atlas order. Frame indices start at zero, `rect` is [x, y, width, height], `ms` is the hold time and `muzzle` is local to the cell. `shotFrame` also covers grenades. Where present, `projectileDrawnThrough` is inclusive. Delay drawing a separate projectile until the next frame.
- The game moves the run loops through the world, including the smoking exit. Play the three breaks in order, then use `unshielded`. Cover belongs to the level. Select 渔港 and 掩体后投弹 to see it in the viewer. The viewer repeats one-shot clips after a pause. The contact sheet has one row per clip in JSON order.
- I used the built-in image tool for pose studies. The final art uses hand-set poses and shared pixel drawings, including details from the supplied helmets, boots and shield. I checked enlarged poses and silhouettes and revised the sleeves, gait, weapon grips, release poses and floor contact.

Run `python3 build.py` from the parent folder to rebuild and check the exports. `python3 proof.py` makes review sheets. `node test_viewer.cjs` tests playback with simulated browser controls. Chrome exited before rendering here, so browser layout remains unverified.
