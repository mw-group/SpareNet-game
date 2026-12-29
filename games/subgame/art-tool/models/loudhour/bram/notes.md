# Bram at the pier

84 movements use 40 leg, 123 upper and 132 full-body cells. The 84 strips use Bram’s revolver for armed poses. The 34 clips in `equipped/` show the matching long and shoulder weapons. The photo, hook, throws and whole-body actions leave the gun stowed.

## Assembly

Use Rosa’s 160 × 128 grid. Mirror about x 72, with ground at y 116. Align hips, draw legs and upper, place the gun’s grip at `hand`, turn it clockwise by `angle`, restore `overGun` from the upper, then draw `hand.png`. Use `muzzles[weapon name]`. For `runRects` or `follow`, use the matching `travel.png` cell and cover. Add the supplied offset to the hand layer and weapon points.

## Measurements

- Ready spans rows 50–115. Eleven upright expressions measure 30 px from cap to beard. All 268 sampled cap and face pixels matched the palette-mapped cast. The run reference shows Rosa, so Bram has his own shoulder roll and stride.
- All 5,856 waist pairs overlap throughout a 21 × 9 area. In 2,768 weapon assemblies the gun never changed an occupied pixel in the face sample. No corresponding silhouette matched Rosa’s.
- The run covers 84 px in 560 ms. Hip rows repeat 92, 96, 94, 90, 88. The sole retreats 9 px per 60 ms of contact. Measured world drift was 0 px in both directions at 150 px/s. Both feet then clear the deck by 2 and 10 px.
- The 1,231 poses including travel variants have two arms, two hand positions, two legs, one head and one carrier for three sticks. No shirt buttons or wheels. Fingers group under the thumb. Hidden digits cannot be counted independently.
- Binary alpha, single-pixel spacing, no isolated pixels. Bram uses 23 colours, 24 with all weapons. The palette and seven shared guns are unchanged. The laser’s 13 pixels of `#FFE578` are the sole off-palette exception.
- All 295 embedded 8× Canvas views matched the 2× sheet. All 118 GIFs passed grid and timing checks. Keyboard and pointer callbacks passed in Node Canvas. Chrome produced no screenshot, so browser layout and physical touch remain unverified.

## Weakest frames

Counting from one, the trailing boot nearly disappears behind the charges in crouch-walk 2. The forearm obscures most of the beard in swim 5. The match and fuse share a tiny highlight in special 4.

## Rebuild

Run `python3 build.py` from the project folder. For the checks run `python3 inventory.py`, `sh preview.sh`, `python3 verify.py` and `python3 contacts.py`. The preview uses the existing Node Canvas module. The pose study in `review/keys.png` is for reference only.
