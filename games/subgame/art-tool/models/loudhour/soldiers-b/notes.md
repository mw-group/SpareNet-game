# Grey Army

615 cels in 91 clips. Rebuild from the project folder with `python3 build.py`. The built-in image tool supplied the pose board in `study/design.png`. Its prompt is in `study/prompt.txt`. The final art uses hand-written pixel clusters, shared costume parts and pose coordinates. No finished figure is rotated or scaled for another frame.

## Import

Each atlas has one clip per row. Skip empty cells. Read `soldiers[id].animations[key].frames` in order. Rectangles are atlas x, y, width, height. Durations are milliseconds. Origin and muzzle coordinates start at the cell’s upper left. Indices are zero-based.

- Standard cells are 128 × 112 with origin (64, 100). The crew uses 192 × 112 with origin (96, 100). The diver uses 128 × 144 with origin (64, 100) for room below the pier.
- Attacks hold frame 2 for 550 ms. Fire on frame 3 and again on 5 for the crew. Use `shotFrames` for projectiles. The flamer’s `flame` events continue the jet. Muzzle flashes can outlast the shot.
- Crew clips show both men. `gunner-*` and `loader-*` leave the partner standing. The runaway fires accidentally before `discard`. His run, backward glance and wave follow the discard.
- Apply world movement in the game, including the smoking exit, fall and rocket flight. Cels contain local jumps and recoil. Align the climb to the pier edge at (69, 100) with water at y = 134. Swimming uses y = 100.

## Review

The Chinese viewer shows a fixed 57 px Rosa at 3×. It replays single actions after a pause. `sheet.png` shows every used cell at 2× in JSON order. Review passes covered shoulder and hem shading, stride silhouettes, grips, faces, projectile clearance and effects.

The build checks palette, alpha, single pixels, edge clearance, grid scale, duplicate cels within clips, hand and boot placements, weapon counts and shot coordinates. Open hands use five digits. Grips group the fingers. The viewer logic ran in Node with a simulated canvas and a Pillow replay. Chrome exited before loading the file, so browser layout remains unverified.
