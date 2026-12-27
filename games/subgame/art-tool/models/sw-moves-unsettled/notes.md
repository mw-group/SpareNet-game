# The Unsettled · eleven motions

2,798 triangles · 1 connected shell, 0 loose pieces · Silt · 1,024 × 1,024 JPEG. The original mesh, UVs, weights, texture and inverse binds match byte for byte. The node hierarchy and rest transforms match the source. Only the eleven new clips are present.

## Playback checks

I replayed all 957 keyed times, including every frame at 30 fps, the half-frame end of `hurt` and additional samples around contact. All 22 bones have linear rotation tracks. Only the hips translate. The root stays at the origin.

| Clip | Samples | Lowest vertex, mm | Slip, mm | Elbow bend, ° | Knee bend, ° | Crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| notice | 37 | 0.0 | — | 37.9–93.2 | 114.2–115.0 | 0 |
| hugs | 146 | 0.0 | 0.01 | 6.7–97.3 | 45.3–119.9 | 0 |
| hugs-hold | 73 | 34.9 | — | 56.4–101.5 | 96.7–124.0 | 0 |
| settles | 145 | -3.1 | 5.17 | 6.7–89.8 | 11.2–70.1 | 0 |
| settled | 181 | -3.3 | 0.00 | 51.8–80.2 | 11.2–15.6 | 0 |
| again | 91 | 0.0 | — | 6.7–116.9 | 27.9–115.0 | 0 |
| hurt | 28 | 0.0 | 0.00 | 6.7–13.7 | 39.6–67.6 | 0 |
| open | 67 | -2.8 | 0.01 | 6.7–97.9 | 42.0–67.6 | 0 |
| killed | 76 | -5.6 | 0.00 | 64.9–123.4 | 42.5–64.4 | 0 |
| rise | 34 | 0.0 | 0.01 | 6.7–86.7 | 42.0–67.6 | 0 |
| die | 79 | 0.0 | 0.84 | 6.7–116.9 | 39.4–67.6 | 0 |

Slip is the largest horizontal displacement bound over a continuous plant, measured on rigid foot vertices while the sole is within 10 mm of the ground. A dash means no sustained plant. Both heels in `hugs` plant from 0.40 to 0.94 s. I added 0.50 m of forward travel at constant speed from 0.80 to 1.10 s. Residual slip was 0.007 mm left and 0.002 mm right. The feet lift clear for the rest of the step.

Bend is measured from straight. Knee and elbow poles guide the two-link IK. No bend plane reversed. The largest turn between consecutive samples in upper-limb coordinates was 28.8°. I checked non-adjacent triangles after welding the UV seams. The 946 additional midpoints between keys also had zero crossings and a lowest vertex of -5.4 mm.

All prescribed joins matched exactly in the replay. The `settled` loop had a seam error of 0.00 mm in position and 0.00 mm/s in velocity.

## Timing

The `hugs` warning spans 1.91 m between the centres of the two end rims at 0.62 s and 1.94 m at 0.94 s. The only outgoing blow lands from 1.00 to 1.20 s. Peak speeds use the centre of each skinned spade with game travel added. Depth is from the moving root.

| Spade | Fastest interval, s | Speed, m/s | Depth, m |
| --- | ---: | ---: | ---: |
| L | 1.0833–1.0917 | 17.31 | 1.184 |
| R | 1.0833–1.0917 | 17.48 | 1.158 |

`die` ends 0.022 m above ground. `again` raises the hips 0.35 m and reaches 0.349 m of clearance. The game supplies the sword, hero and stone. The stone centre is approximately 0.294 m forward and 0.046 m up from the chest pivot in its unposed axes.

## Art review

I checked twelve evenly spaced views per motion from the front, side and over the hero, then revisited the cross in black. The revisions cleared the knee paths, steadied the foot release and brought the cheek down to the spade.

The smallest gesture is a compromise. There are no separate fingers on the accepted rig, so a single slow roll of the spade edge stands in for the sleeping finger. It is subtle at game distance.
