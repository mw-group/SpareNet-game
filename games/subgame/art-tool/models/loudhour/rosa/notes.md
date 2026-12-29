# Rosa at the pier · Round two

84 movements contain 40 lower, 123 upper and 132 whole-body exposures. The 84 strips use Rosa’s pistol for armed previews. The 34 extra clips in `equipped/` show the long and shoulder poses with their matching weapons. Rosa stows the gun for gestures and the body-first dash. In the viewer, 剪影检查 toggles silhouettes. Click a movement to step through it at 8×.

## Assembly

Use 160 × 128 cells. Align the upper hip with the lower hip and translate all upper points by the same amount. Draw the legs and upper, rotate the gun clockwise around its grip to meet `hand`, repaint the upper’s `overGun` rectangle to keep the cheek in front, then draw the hand layer. Use `muzzles[gun name]` for the selected gun. Mirror the result about x 72. Ground begins at y 116.

For a run, index `runRects` and `runOverGun` by leg frame. Use `travel.png` and add `runOffset` to the grip, hands and muzzles. When present, `follow[leg name][index]` supplies the corresponding rectangle, cover and offset for other footwork. All other combinations use the base upper.

## Measurements

- Ready pose spans rows 59–115. The eight upright expressions measure 20 px with the cap. All 300 occupied reference pixels in the 26 × 16 cap, hair and eye sample matched. The tucked and reclining views have separately drawn outlines.
- All 5,856 waist combinations filled the middle 7 × 7. Minimum overlap was 104 of 143 sampled cells. No cheek changes appeared in 2,768 assembled weapon checks. Gun lengths span 30–48 px.
- The 560 ms run covers 84 px at 150 px/s. Hip rows repeat 92, 94, 93, 91, 90. The 16 px sole retreats 9 px per 60 ms contact with zero world drift in either direction. Both boots clear the floor by 1 then 7 px in each half-cycle.
- The art uses 24 of 96 sampled colours, binary alpha and single-pixel spacing. No isolated pixels or clipped cells. Nine separate cap exposures are intentional. The part audit found two hands and legs, one head and bag, two studs and two scarf ends per pose. Fingers are grouped behind the thumb. Individual hidden digits cannot be verified.
- All 295 embedded 8× Canvas renders matched the 2× sheet. All 118 GIFs passed timing checks. Keyboard logic and touch callbacks passed locally. Chrome aborted at startup, so browser layout and physical touch remain unverified.

## Weakest frames

Counting from one, climb-over 4 crowds the far hand against the cheek. Somersault 5 briefly stacks the far fist against the inverted face. In swim 4 and 8 the boots overlap during the kick change.

## Rebuild

From the project folder run `python3 build.py`, `python3 inventory.py`, `sh preview.sh`, then `python3 validate.py`. The preview uses the existing Node Canvas module. `python3 art_direct.py` groups the 8× renders and silhouettes for inspection. `python3 pack.py` creates the archive. The built-in image tool supplied the pose study in `review/keys.png` using `review/keys.txt`. Rebuilding the sprites needs no image service.
