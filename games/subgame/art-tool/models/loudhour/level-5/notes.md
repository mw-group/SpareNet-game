# Level 5 · The chain ferry

The mine is 7,040 × 360. At x 1,520 climb to the gun cart or follow the cage and water wheels below. Both routes reach the ferry at x 3,376. The supplied tank guards the landing. The auger waits in the drilled chamber at x 6,711.

## Using the art

- Read `map.json` in ascending z order. Positions use the top left in world pixels. Events and cast positions use the standing surface for y. Each tile row advances by 16 pixels. Atlas coordinates in `tiles.json` are pixels.
- Sheets run left to right, starting at frame zero. The asset size describes a single frame. Match the bottom centres of breakable props and their debris. Wrecks share the intact frame's origin. Hide attached effects when their machine breaks.
- The overview repeats each depth at phase zero. Shots use that same alignment. For scrolling, offset each depth by the rounded camera x times its scroll factor. Keep attached pieces together when their parent moves.
- The route, timing and collision data are design placements. Jump distances, four-player visibility and encounters still need an engine playtest.

## Rebuilding

From the project directory run `python3 build.py` then `python3 verify.py`. The built-in image tool supplied the studies in `designs/`. The build resolves the cutouts onto native cells, repairs details and draws the remaining art in code. The reference cast, run and foe sheets use 5×, 4× and 6× grids respectively. Rosa stands 57 pixels tall. The supplied poses preserve occluded hands and grouped fingers.

The supplied palette is copied unchanged. Contact sheets in `review/` cover the silhouettes, route staging, damage, motion and final shots. Only the requested large shots use enlarged pixels in the export.
