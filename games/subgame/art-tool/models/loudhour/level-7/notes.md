# Level 7 · Night crossing

Run `python3 build.py` from the project folder to rebuild all PNGs, JSON and review sheets offline. `python3 check.py` verifies the exported files. Keep `refs/` and `design/` with the programs. The three built-in image studies and their prompts are in `design/`. I sampled those designs onto the game grid and drew the repairs, alternate states, scenery, tiles and animation in code.

The 7,040 × 360 overview freezes the map in draw order. Coordinates are top left in game pixels. Tile lists advance by 16 px. Frame indices start at zero and run across each row. The ranges in `tiles.json` and `assets.json` include both ends. Draw tank cell 9 behind 11 for the complete vehicle. The two routes reunite at x 4168. The short gaps between the broken bridge ledges are jumps.

Open `../review/motion.html` locally. Drag or use the arrow keys to pan, Enter to scroll, Space to pause, 1–8 to jump, D to compare alternate art, B to break or reset cover. It shows the background with moving layers. The eight screenshots use the fixed overview plus the supplied cast. The foe sheet has a 6× source grid. Rosa stands 57 px high.

The palette file is copied exactly. Off-palette cast shades were remapped. Small hands and hidden limbs read as clusters, so individual fingers cannot always be counted. Encounter markers and collision edges are layout data. The game engine, network play and jump physics were not tested.
