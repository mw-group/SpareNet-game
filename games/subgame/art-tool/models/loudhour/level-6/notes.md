# Level 6 · The morning fleet

Run `python3 build.py` here to rebuild the PNGs, JSON and review sheets offline. `python3 verify.py` checks the exports separately. The overview is 7,040 × 360. Only the large shot proofs in the export are enlarged.

The built-in image tool supplied the design and roll study in `design.png` from `design-prompt.txt`. I sampled the mast and two hulls onto the game grid and redrew details. The other scenery and aircraft use scripted pixel drawing. The supplied cast uses 5× cells, the run sheet 4× and the foes 6×. I remapped their colours for the shots. Small or hidden fingers and far wheels are difficult to distinguish at this scale.

Read `map.json` in draw order. Positions are top left in pixels. Tile rows index `tiles.json` from zero. The sun appears once. The fork is a cutaway from x 2000 to 4096. The midboss flies over the open stretch, before the flagship's detachable deck. The events and movement values are placement guidance. I haven't playtested them in the game.

`assets.json` lists frame sizes, rates, damage pairs and floor heights. Sheets run left to right from zero. Biplane frames 0, 1–8 and 9 are intact, roll and damaged. Replace the resting bridge or skin with its motion sheet at the same origin. Heights are local to each frame. Align each break sheet's anchor with the whole prop's bottom left.

The review passes corrected fabric holes, layer joins, parked wheels, boot contact, wreck silhouettes and dangling fragments. The verifier reconstructs the overview from exported pieces and tests the palette, alpha, grid, seams, heights and 3× copies.
