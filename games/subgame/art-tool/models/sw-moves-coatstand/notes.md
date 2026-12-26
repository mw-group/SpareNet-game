# Coat stand

4,450 triangles across 2 connected shells after welding UV splits. The body has 3,754 triangles and the stand has 696. Both reference JPEGs are unchanged, 1024 × 1024 for Porcelain and 512 × 512 for Washi. Keeping the supplied art requires two textures, as in the accepted pole animations.

## Playback checks

All 32 bones have linear keys in each of the eight clips. The root stays at zero. The figures below use the exported skin at all keys, midpoints and 30 fps frames. Slip is the greatest separation of the same sole contact point within a plant after adding the specified game travel. Push-off rolls about the toe. Floor values include the weapon. Turns are maximum local rotations over one 30 fps frame.

| Action | Seconds | Samples | Slip mm | Below floor mm | Knee ° | Elbow ° | Turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| coat-stand-light1 | 1.06 | 157 | 1.09 | 0.45 | 8.4–102.1 | 4.1–134.0 | 59.9 |
| coat-stand-light2 | 1.04 | 155 | 2.38 | 1.76 | 18.3–108.6 | 26.7–139.4 | 53.0 |
| coat-stand-light3 | 1.14 | 165 | 0.88 | 0.50 | 8.4–109.7 | 4.1–138.0 | 48.5 |
| coat-stand-heavy | 1.42 | 211 | 1.63 | 1.06 | 36.4–118.8 | 25.0–138.0 | 55.9 |
| coat-stand-run-hit | 1.12 | 168 | 3.61 | 3.54 | 8.4–133.3 | 34.3–143.3 | 54.8 |
| coat-stand-roll-hit | 0.94 | 118 | 0.65 | 0.36 | 44.7–128.2 | 4.1–138.0 | 43.1 |
| coat-stand-fall-hit | 1.00 | 119 | 0.41 | 0.28 | 46.4–147.8 | 4.1–135.5 | 44.8 |
| glide | 2.40 | 75 | air | 0.00 | 17.1–68.0 | 4.4–37.0 | 2.8 |

All seven finishes and the light1 and heavy openings match pole-ready on every channel. Light2 and light3 start at the previous cut’s 0.74 s key. Run opens on push-off. Roll opens with the rear knee 2.3 mm above ground. Fall opens 52.5 mm up and the hooks first contact at 0.058 s, rattle and release at 0.60 s.

All seven peak crown speeds fall inside HIT, at 0.455, 0.370, 0.508, 0.681, 0.454, 0.339, 0.044 s in clip order. Peak horizontal reaches at the crown’s terminal plane are 3.001, 3.306 and 3.099 m for the light chain, 3.100 m for heavy and 2.810 m for roll. During the heavy catch the centre moves 1.2 mm as the hooks turn 20.0°, followed by a 120.0° wrench.

Blender mesh checks found no weapon contacts outside the right hand and no cloth centreline crossings through the back or legs beyond the attachment area. Cloth is unskinned. The glide hides the stand by scaling gripR to one millionth inside the fist. The shield face uses gripL local +Z. The vertical forearm puts the fist 0.434–0.451 m above the head. The loop closes to 0.000 mm with 0.00006 m/s maximum joint velocity difference.

## Artist’s note

The leftmost part of the low sweep has less reach than the centre. I kept clearance for the flared butt and the planted knee. The glide fist also falls a little short of 45 cm at one end of the sway.

Rebuild with `node blender.mjs make.py`. The Blender scene and contact checks are saved in `tmp/`. The unlit sheet and checks can also be regenerated separately with `python3 sheet.py` and `python3 report.py`.
