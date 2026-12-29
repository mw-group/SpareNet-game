# Rosa at the pier · Round three

Open `test.html` offline. Run with A/D or ←/→. Hold ↑ or ↓ for vertical aim, or combine with movement for a diagonal. S crouches. Space jumps, a second press rolls. J fires, K throws, U strikes, L dashes and 1–8 select weapons. Tap a gallery card to step through at 8×.

## Reading the artwork

The 84 movements retain their timings. In `up-large.png`, the four groups show standing, running, airborne and crouched poses. Each group runs from straight up to straight down. Read the five columns for each hold as aim, three recoil frames and the neighbouring transition toward level. Black silhouettes omit the gun. The 84 strips use the pistol. The 34 clips in `equipped/` use the matching long or shoulder weapon.

Align the hips in 160 × 128 cells. Ground starts at y 116. Mirror about x 72. For standing poses with a positive `brace`, take the lower rectangle and hip from `stand.frames[0].braces[brace]`. Use `runRects`, `runHeads` and `runOverGun` for running, or `follow[leg name][index]` where present. Both select `travel.png`. Add `runOffset` or `offset` to the hand layer and weapon points.

Draw lower, upper, weapon rotated clockwise about its grip to `hand`, then the upper’s `overGun` region and the hand layer. Use `muzzles[weapon name]`. On the upward diagonal `rearHand` marks the thumb on the barrel axis. The grip pivot sits below that line.

## Measurements

- Ready height is 57 px. All eight new head angles measure 20 px before cap lift. The part audit counted two hands, two legs, two jacket studs, one bag and two scarf ends. Fingers are grouped behind the thumb. Hidden digits cannot be verified individually.
- All 7,732 waist checks filled the central 7 × 7, with at least 104 of 143 cells overlapping. All 7,728 equipped checks left the cheek intact. All 32 upward diagonal checks gave equal horizontal and vertical distances from thumb to muzzle.
- Run hips repeat 92, 93, 92, 91, 91. Each fixed upper pose travels 2 px vertically. The 560 ms stride covers 84 px at 150 px/s. The viewer advances every refresh, with 450 canvas pixels of travel per second at simulated 30, 60, 120 and 144 Hz. Interpolated boots varied by 2 canvas pixels during each plant, measured every 5 ms in both directions.
- Rosa uses 24 of 96 reference colours, binary alpha and a single-pixel grid. All 295 embedded Canvas frames at 8× matched the 2× sheet. All 118 GIFs passed timing checks. All 233 unaffected sheet cells, 456 unaffected travel cells and 57 unaffected GIFs matched round two.
- The viewer embeds 41 supplied effect sheets and the rifleman. The effects guide gives anchors and timing. I chose the projectile speeds in native px/s. Pistol 490, machine gun 740, shotgun 610 with slower outer pellets, rocket 105 rising to 910, grenade 315 horizontally, sniper 1,550. Flame reaches about 60 px. Laser contact is immediate. Each weapon passed a hit, fall and return cycle. Chrome aborted at launch here. Canvas, keyboard logic and touch callbacks passed, while browser layout and real touch remain unverified.

## Weakest poses

Straight down from a crouch, the 48 px launcher leaves little room for the rear elbow. On the first heavy upward recoil the sight comes close to the cheek. The approved climb-over 4 and somersault 5 still crowd a hand against the face.

## Rebuild

Run `python3 build.py`, `python3 inventory.py`, `sh preview.sh`, `python3 final_checks.py` and `python3 direction_check.py`. The preview uses the existing Node Canvas module. `python3 art_direct.py` groups the renders. `python3 pack.py` makes the archive. The built-in image tool supplied the study in `review/round3/study.png` using `review/round3/prompt.txt`. Rebuilding needs no image service.
