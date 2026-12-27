# The Copyist · motion set

13 actions at 30 fps with extra subframes. All 27 joints have LINEAR rotation keys. The root stays fixed. The original 515,912 bytes of model and image data, node hierarchy, inverse binds and rest transforms match the source. Only the animation block has been replaced.

2,800 triangles (2,768 body and 32 sheet). One embedded 1,024 × 1,024 JPEG. Six connected shells before UV splits, comprising the continuous figure, two leaves, two rolls and the loose sheet.

## Playback checks

Checked all exported keys and a 120 Hz grid, 2,862 samples in total. Slip is the largest displacement of any sole vertex from the start of its planted interval after adding game travel. Floor is the lowest visible vertex. Joint angles are interior angles in degrees, with 180° straight.

| Action | s | Samples | Slip mm | Floor mm | Knee ° | Elbow ° |
|---|---:|---:|---:|---:|---:|---:|
| notice | 0.90 | 109 | 0.11 | -0.31 | 143.7–163.7 | 131.5–178.4 |
| line | 1.70 | 261 | 3.57 | -9.39 | 55.4–163.2 | 107.6–179.4 |
| stroke | 1.50 | 246 | 3.29 | -4.18 | 74.7–156.0 | 87.9–179.3 |
| stroke2 | 1.50 | 246 | 3.36 | -1.23 | 74.6–171.1 | 69.4–179.3 |
| dries | 2.90 | 440 | 0.49 | -1.18 | 51.1–156.0 | 95.6–179.3 |
| full | 1.60 | 193 | 0.04 | -3.17 | 122.4–156.0 | 53.0–179.3 |
| looks-up | 1.20 | 189 | 0.38 | -2.05 | 39.0–156.0 | 60.1–166.7 |
| hurt | 0.45 | 55 | 0.00 | -0.55 | 119.1–156.0 | 95.6–179.4 |
| open | 2.20 | 271 | 0.61 | -1.04 | 35.7–156.0 | 87.2–179.3 |
| killed | 1.60 | 194 | 0.25 | -3.77 | 62.9–68.6 | 88.1–179.3 |
| rise | 1.10 | 135 | 2.36 | -4.10 | 33.5–160.2 | 69.3–179.3 |
| die | 3.20 | 412 | 4.27 | -8.82 | 37.8–156.0 | 61.6–179.3 |
| hurries | 0.84 | 111 | 0.03 | -0.01 | 92.4–140.8 | 94.1–168.5 |

No reversed bends. The lowest dot product of the projected bend and its IK pole was 0.955. No nonadjacent triangle crossings were found between the tested limbs (sleeves, cuffs, shafts, brushes and lower legs) and the torso, neck, rolls or bound stack. This test excludes robe folds and loose leaves.

The hurries loop closes exactly in pose at 0.84 s. Maximum incoming/outgoing vertex velocity difference was 0.28 mm/s at a 10 μs interval. The four contacts cover 2.10 m of game travel. The seated entry matches writes. The stroke handoff at 0.85 s and both cuts through open, killed and rise match to within 0.00001 in the skin matrices.

## Contact

Measured at 600 Hz on the right ink point or the centre of the left split tuft, with game displacement added.

| Action | Brush | Hit s | Peak s | Peak m/s |
|---|---|---:|---:|---:|
| line | right | 0.85–1.00 | 0.9075 | 55.73 |
| stroke | right | 0.65–0.80 | 0.7275 | 68.12 |
| stroke2 | left | 0.55–0.70 | 0.6275 | 68.17 |

The line tip reaches 3.00 m high and 2.70 m forward relative to the root. Both sweeps run from 95° on the drawing side to 70° across at 2.30 m radius. Keep the scale tracks enabled. The upper arms use animated stretch and the sheet joint collapses out of view outside dries, full and looks-up. The heap and sword belong to the game.

## Art notes

The broad sweeps need up to 1.43× arm scale. The enlarged sleeve is most apparent in a frozen side view. The last sheet transfer in dries is quick, and the loose page can disappear edge-on against pale walls. The bristles overlap the sheet briefly as the single page changes roles in full.

Rebuild with `node blender.mjs make.py`, then `python3 -B plates.py`. Run `python3 -B playback.py proof` for the front, side and over-the-shoulder strips in `tmp/`.
