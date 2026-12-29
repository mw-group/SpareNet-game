# Ines at the pier

90 movements, 317 timed frames. The hero has 40 lower, 123 upper and 139 whole-body frames. The wall has 15. The gallery and sheet show the matching weapon family. The 90 strips use the officer’s pistol for armed poses. The 34 extra GIFs in `equipped/` show long and shoulder weapons. Ines stows the gun for gestures and full-body actions.

## Assembly

Use Rosa’s 160 × 128 cells. Align hips, draw legs and upper, place the gun by its grip, repaint `overGun` from the upper and add the hand layer. Use the selected gun’s `muzzles` entry. For footwork, index `travel.png` via `runRects` or `follow` and apply the recorded offset to hands and weapon points. Mirror about x 72.

From special frame 5, draw the referenced 96 × 60 wall in front at `wall.origin`. The viewer automatically folds it after a hold. The three damage frames are separate states.

## Measurements

- Ready spans rows 52–115. All 347 occupied pixels of the 26 × 18 cast head sample match after palette mapping. The run reference shows Rosa. Ines’s upright gait is new.
- Run covers 84 px in 560 ms. Hip rows repeat 88, 90, 88, 86, 85. The 12 px sole retreats 9 px per 60 ms contact. World drift was zero at 150 px/s in both directions. Airborne clearances were 1 and 6 px.
- All 4,920 waist pairings filled the central 7 × 7. Minimum overlap was 100 of 143 sampled pixels. All 7,312 compatible weapon checks passed for cheek coverage and muzzle position.
- All 302 character poses traced two legs, two palms, a head, pouch, epaulette and shield. There are two front buttons, sometimes hidden. Hidden digits cannot be counted visually. No wheels are part of the character.
- Binary alpha, unit pixel pitch and no isolated pixels. The indexed set uses 23 colours. `palette.png` is unchanged. Rosa’s laser has 13 off-palette highlights in `guns.png`. Use `guns-indexed.png` for strict imports. It maps only those highlights from #FFE578 to #FFE873.
- All 317 embedded 8× Canvas views matched the sheet. All 124 GIFs passed timing checks. Keyboard and pointer callbacks ran in Node Canvas. Browser layout and physical touch remain unverified.

## Weakest frames

Counting from one, the legs overlap in double-jump 4, the far boot is hard to read in swim 3, and the shield hides most of the throwing hand in throw-crouch 5.

## Rebuild

Run `sh rebuild.sh` in the project root. The build uses local Python, Pillow and NumPy. The viewer check uses the existing Node Canvas module. The built-in image tool supplied the pose study in `review/study.png`. The prompt is in `review/study.txt`. The sprites rebuild offline.
