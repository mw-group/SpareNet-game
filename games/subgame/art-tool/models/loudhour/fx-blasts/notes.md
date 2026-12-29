# Harbour effects

78 native-size sheets, 777 cells. Open `test.html` offline. Select a drawing to step through it. 四人混战 plays the set over 12 seconds. 完整画面 fits the full field on a smaller display. The reference scene and cast appear only in the viewer.

Read `effects.json` left to right, then down. Coordinates start at the top left. Subtract `anchor` from the world position. `ms` gives each cell's duration. Each debris sheet has four independent rows of eight turns. Turret aim, wall damage and the two footprints are selectable poses. Weather tiles repeat every 160 × 120 pixels.

No weapon list came with the art. I chose pistol, submachine gun, shotgun, rifle, machine gun, rocket launcher, flamethrower and grenade launcher. Bram's charge is a timed demolition bundle.

I used the built-in image tool for the blast study, then redrew the silhouettes with pixel paths, shared folds and keyed motion. The large blasts share some smoke shapes. Reviews revised fold detail, plume timing, spray, debris cuts, burst widths and tile edges.

Run `python3 build.py` from the parent directory. `python3 verify-viewer.py` also uses local Node to exercise playback and replay canvas calls. Browser layout remains unverified because Chromium aborted at launch.
