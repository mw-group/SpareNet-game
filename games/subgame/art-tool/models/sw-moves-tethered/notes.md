# The Tethered One

3,196 triangles, 2 connected shells after welding UV splits. The figure has 2,690 triangles and the stone with its binding has 506. One embedded 1024 × 1024 JPEG, unlit. All 32 joints have linear keys in each action. The scene, skin, materials and first 728,444 binary bytes match the reference exactly. Only the eight new actions are present.

## Playback checks

I evaluated the exported skin at every 30 fps frame and every extra key, 698 samples in total. Heights are the lowest vertex in millimetres. Flexion is measured from straight in degrees.

| Action | Seconds | Samples | Figure | Stone and cord | Knees | Elbows |
|---|---:|---:|---:|---:|---:|---:|
| stonefall | 3.00 | 123 | 170.7 | 0.0 | 8.8–53.0 | 16.5–66.1 |
| ropewhirl | 1.50 | 133 | 389.5 | 0.0 | 10.6–50.3 | 19.8–64.5 |
| hurt | 0.60 | 48 | 515.3 | 0.0 | 12.5–50.0 | 22.6–66.4 |
| open | 2.20 | 117 | 29.7 | 0.0 | 26.2–52.0 | 28.2–61.7 |
| killed | 1.60 | 70 | 1.2 | 0.0 | 18.3–32.2 | 28.2–35.2 |
| rise | 1.00 | 33 | 1.4 | 0.0 | 18.3–58.0 | 29.6–61.7 |
| die | 3.00 | 144 | 720.7 | 0.0 | 14.4–49.4 | 21.7–61.7 |
| notice | 0.90 | 30 | 704.9 | 0.0 | 12.5–49.4 | 15.3–64.5 |

- Root displacement was 0.000 mm. Adding 3.2 m of uniform forward travel from 0.62 to 1.00 s gave 0.000 mm maximum movement at a planted stone vertex. The floor drag from 2.40 s is intentional. No foot plants occur. Minimum foot clearance was 224.3 mm.
- All elbows and knees stayed on the intended side of their IK plane, with at least 32.2 mm of bend toward the pole. Triangle overlap tests found 0 limb crossings of the torso or head.
- Stonefall, hurt and notice close to 0.0000 mm and 0.0000 mm/s at the seam. Maximum deviation from the specified idle endpoints was 0.0000 mm. The three direct cuts at 1.35 s of stonefall, the end of open and the end of killed match to 0.0000 mm.

## Timing

Stone speeds include game travel and use the stone centre over adjacent keys.

- **Stonefall** lifts the hips 1.400 m by 0.50 s. The fastest interval is 0.9917–1.0000 s at 59.57 m/s. The stone stops 1.350 m forward at impact and stays there through 2.40 s.
- **Ropewhirl** peaks at 72.03 m/s over 0.6167–0.6250 s. From 0.45 to 0.78 s it sweeps 360.0° left at 1.030 m height, reaching 2.300 m radius.
- **Open** leaves the centre of the breast at 0.900 m. Killed reacts to an external sword at 0.60 s and its withdrawal at 1.05 s. **Die** uses the hips as the height reference and ends at 7.000 m.

## Art review

I reviewed front, profile and elevated player strips and black warning silhouettes across multiple passes. The main revisions separated the stone from the hips in ropewhirl, led the slam with the stone and lifted the train clear of the ground.

The cord stretches for the long throws and bends visibly at its five links. The train overlaps itself and occasionally the cord during the collapse. The cuff brushes the feet during release, and the cord can pinch against itself near the knot.
