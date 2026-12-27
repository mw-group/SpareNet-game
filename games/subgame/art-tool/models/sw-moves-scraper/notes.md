# Rust-scraper  /  motion set

Eleven actions at 30 fps. Every action keys all 23 bones with linear interpolation. The root is fixed at the origin. The sack has no scale animation. Its upper and lower controls follow the body at 3.3 and 5.3 frames.

The first 632,884 binary bytes, mesh definitions, materials, nodes and skin match the reference. One 1024 × 1024 embedded JPEG. Three connected shells in the file, one per mesh. The body has 2,216 triangles, the full sack 480 and the empty sack 288. Total 2,984. The game displays two shells at once, either 2,696 or 2,504 triangles.

## Playback checks

Tested 4,308 poses in the exported GLB at 1/8 frame intervals plus authored key times. Slip measures the largest heel or toe displacement during each plant after adding the specified uniform game travel. Floor is the lowest vertex across both sack states. Flexion is measured from straight.

| Action | Seconds | Slip mm | Floor mm | Elbows ° | Knees ° |
|---|---:|---:|---:|---:|---:|
| notice | 0.70 | 0.08 | -0.08 | 19.6–89.8 | 45.8–82.9 |
| scrape | 1.35 | 1.17 | -1.20 | 10.0–110.9 | 57.8–127.8 |
| scrape2 | 1.65 | 0.65 | -0.66 | 9.8–95.7 | 39.0–122.6 |
| plane | 2.20 | 0.24 | -2.51 | 10.0–119.1 | 26.7–138.9 |
| puff | 1.10 | 0.82 | -0.38 | 9.8–125.3 | 52.4–126.3 |
| burst | 2.20 | 1.30 | -1.00 | 9.8–111.4 | 27.1–99.4 |
| hurt | 0.45 | 1.52 | -1.34 | 39.5–131.8 | 67.8–123.8 |
| open | 2.20 | 0.12 | -0.07 | 10.0–69.6 | 67.5–110.5 |
| killed | 1.60 | 0.13 | -1.87 | 9.8–70.3 | 62.4–94.6 |
| rise | 0.90 | 0.18 | -1.87 | 10.1–104.9 | 54.5–131.6 |
| die | 3.20 | 0.05 | -3.52 | 25.3–110.7 | 67.8–142.1 |

No reversed bends. The minimum signed alignment with the IK bend direction was 0.999. Triangle tests found no limb crossings through the trunk, head or opposite limbs outside the shared joint transitions. These checks exclude cloth touching the body and the deliberate reach into the sack.

The six clips that return to their own starting pose close with zero position and velocity mismatch in place. The other five have distinct endpoints. The largest vertex mismatch at a handoff or against the supplied scrapes start was 0.000047 mm. The largest joint position difference from the controls on whole frames was 0.000613 mm.

## Blade timing

Peak speed uses the centre of the cutting edge after adding game travel, sampled every 1/1200 s. The time is the end of the fastest interval. Reach is measured forward from the root at the centre crossing or floor impact.

| Action | Edge | Peak s | Speed m/s | Reach m |
|---|---|---:|---:|---:|
| scrape | Right | 0.5933 | 39.19 | 1.604 |
| scrape2 | Left | 0.5375 | 45.33 | 1.699 |
| plane | Left | 0.9500 | 53.20 | 1.197 |
| plane | Right | 0.9500 | 60.48 | 1.197 |
| puff | Right | 0.5000 | 44.00 | cloud |

For killed, a downward centre line from 1.1 m in front at 0.92 m high meets the chest first throughout 0.60–1.05 s, at 306–335 mm above ground. The sword, puff cloud, travel and sack swap belong to the game.

## Art review

Reviewed the front, profile and elevated player views with both sacks, including the held poses in black. Reworked the long blade’s silhouette, paired floor contact, shoulder clearance and final sack fall. The weakest angle is puff from directly ahead. The raised elbow reads, but the sack hides most of the scoop.

Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`. The larger six-row strips are in `tmp/film-*.png`.
