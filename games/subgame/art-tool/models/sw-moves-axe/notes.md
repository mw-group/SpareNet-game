# One-handed axe

Blender 5.1 • 20 actions • 30 fps • 32 bones • fixed root

The body has 3,754 triangles in one closed shell, zero loose pieces and one embedded 1024 × 1024 JPEG. The body vertex streams, indices, original inverse binds and JPEG match `sw-body.glb` byte for byte. The four unweighted cloth controls use the rest transforms from `sw-moves-walk.glb`. Both weapons are absent. Blender reimported all 20 actions.

**Attachment.** The preview uses gripR local +Y along the shaft and +Z toward the cutting edge. In axe-jog the socket slides 0.366 m down the shaft to put the head close to the hand. Preserve the socket translation when playing this clip. The seven travel cycles retain the supplied leg timing and tracks.

**Review.** I revised the landing to clear the face, moved the backhand wind-up closer to the ear and separated the hands through the shield strike. The run-hit slide reads mostly through the hips as the feet take the last part of the game's travel. The fall-hit is the hardest beat to read at 30 fps because contact comes just 1½ frames in.

## Export checks

Every action keys every bone with linear interpolation. The two combo handoffs at 0.68 and 0.70 s and all required ready endpoints agree within 0.001 mm and 0.001°. The ten loops close within 0.001 mm. Maximum joint-speed mismatch at a seam was 0.0015 m/s.

I checked every key and every 30 fps frame. Slip is horizontal displacement of the toe or heel while within 1.5 mm of the floor, with game travel added. Side travel uses 2.2 m/s and backpedalling uses 2.0 m/s. Floor columns show maximum penetration. The turn column measures local rotation per 30 fps frame. The 60° limit excludes blows.

| Action | Seconds | Keys per bone | Slip mm | Body mm | Axe mm | Knee ° | Elbow ° | Turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| axe-light1 | 1.02 | 113 | 1.65 | 0.0 | 0.0 | 55.5–119.9 | 4.1–140.0 | 62.0 |
| axe-light2 | 1.04 | 110 | 0.41 | 0.0 | 0.0 | 45.7–115.0 | 4.1–142.0 | 46.4 |
| axe-light3 | 1.28 | 118 | 0.88 | 3.7 | 2.3 | 44.5–129.3 | 4.1–142.0 | 68.2 |
| axe-heavy | 1.46 | 135 | 0.75 | 1.0 | 0.0 | 40.7–123.3 | 24.6–140.6 | 69.2 |
| axe-run-hit | 1.10 | 113 | 1.98 | 4.2 | 0.0 | 3.5–137.5 | 4.1–142.0 | 82.4 |
| axe-roll-hit | 0.90 | 99 | 0.22 | 7.8 | 0.0 | 66.3–133.9 | 56.2–140.1 | 46.9 |
| axe-fall-hit | 1.00 | 80 | 0.04 | 0.0 | 3.2 | 58.5–128.2 | 25.5–140.0 | 44.8 |
| axe-kill | 1.60 | 129 | 0.25 | 0.0 | 0.0 | 3.5–101.7 | 4.1–142.0 | 88.2 |
| axe-backstab | 1.50 | 122 | 0.00 | 0.0 | 0.0 | 37.0–102.8 | 25.8–140.0 | 80.0 |
| axe-ready | 3.00 | 93 | 0.00 | 0.0 | 0.0 | 65.2–77.0 | 110.0–142.0 | 1.0 |
| axe-idle | 4.00 | 123 | 0.00 | 0.0 | 0.0 | 26.0–37.3 | 33.0–68.9 | 3.1 |
| axe-walk | 1.00 | 123 | 0.12 | 0.0 | 0.0 | 12.4–64.1 | 45.2–89.0 | 13.5 |
| axe-jog | 0.68 | 105 | 0.07 | 0.0 | 0.0 | 16.3–115.6 | 82.7–130.4 | 35.8 |
| axe-run | 0.60 | 147 | 0.12 | 0.0 | 0.0 | 18.3–142.1 | 4.1–139.9 | 53.5 |
| axe-strafeL | 0.80 | 123 | 9.07 | 0.0 | 0.0 | 38.6–92.5 | 115.1–142.0 | 18.7 |
| axe-strafeR | 0.80 | 123 | 8.62 | 0.0 | 0.0 | 36.1–90.9 | 115.1–142.0 | 18.1 |
| axe-back | 0.84 | 129 | 1.80 | 0.0 | 0.0 | 39.2–80.9 | 115.1–142.0 | 14.6 |
| axe-guard | 3.00 | 93 | 0.00 | 0.0 | 0.0 | 75.3–88.8 | 103.6–130.9 | 0.4 |
| axe-guard-walk | 0.92 | 141 | 0.73 | 0.0 | 0.0 | 40.0–86.5 | 102.7–130.7 | 14.2 |
| axe-toss | 0.72 | 89 | 0.13 | 0.0 | 0.0 | 48.2–97.3 | 30.7–140.0 | 43.6 |

## Contact

Peak speeds include game travel. Alignment is the dot product of the cutting direction and edge velocity at peak speed. A value of 1 means the edge leads directly. Blender found no blade intersections, left-arm crossings with the shaft outside the grip, or cloth control lines crossing the body beyond the attachment allowance of 22 mm at the baked keys.

| Attack | Hit or contact s | Peak s | Peak m/s | Alignment |
|---|---:|---:|---:|---:|
| axe-light1 | 0.38–0.50 | 0.428 | 32.9 | 0.93 |
| axe-light2 | 0.36–0.48 | 0.380 | 33.5 | 0.95 |
| axe-light3 | 0.52–0.62 | 0.562 | 46.8 | 0.96 |
| axe-heavy | 0.66–0.76 | 0.713 | 43.7 | 0.94 |
| axe-run-hit | 0.36–0.48 | 0.406 | 41.6 | 0.96 |
| axe-roll-hit | 0.26–0.38 | 0.302 | 44.1 | 0.95 |
| axe-fall-hit | 0.02–0.10 | 0.036 | 47.2 | 0.93 |
| axe-kill | 0.60 contact | 0.584 | 41.7 | 0.88 |
| axe-backstab | 0.55 contact | 0.534 | 47.3 | 0.90 |

The first two cuts reach 1.90 and 1.90 m. Light3 bites the floor 1.75 m forward at 0.60 s. The heavy edge spans to 2.10 m at 0.72 s with its centre 1.15 m high. The fall-hit bites 0.80 m forward. Kill and backstab land at 1.10 m forward × 1.05 m high and 1.00 × 1.35 m respectively.

Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`. The second command reads the exported skin for the unlit sheet, review strips and this report.
