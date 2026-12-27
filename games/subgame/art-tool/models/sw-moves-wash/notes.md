# Bowl wash

3,754 triangles · 1 connected body shell · 0 loose pieces · 1024 × 1024 JPEG. The original mesh buffers, weights, texture and 28 bind matrices are unchanged. The four new cloth joints have zero rest roll and no skin weights. Only the body and armature are exported.

## Playback checks

Both actions run for 5.00 s at 30 fps, with linear keys on all 32 joints. Measurements cover every frame and the extra samples in fast arcs. Turns compare successive whole frames. Blender 5.1 reimported both actions at frames 0–150.

| Action | Samples | Foot slip, mm | Below floor, mm | Knees, ° | Elbows, ° | Peak local turn, ° | Peak world turn, ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| sit-table | 151 | 0.000 | 0.00 | 140.9–147.2 | 104.2–109.4 | 0.05 | 0.05 |
| wash | 370 | 0.000 | 0.00 | 140.9–147.2 | 99.7–130.1 | 11.38 | 19.93 |

- Root travel is zero. The nearest leg or foot stays 34.6 mm behind the table. All four cloth segments clear the body and floor. The front fold lies along the right thigh.
- **sit-table** closes with identical keys on either side of the seam, 0 mm displacement and 0 m/s velocity mismatch. The head dips 2.00°.
- **wash** uses the seated endpoints for the legs, hips, spine and chest, with 0 mm mismatch. The armed stance is excluded. The wiping hand completes 2.00 turns from 0.40 to 2.30 s. Right and left hands settle at 2.70 and 4.10 s, with under 0.001 mm of subsequent knuckle drift.
- The bowl rises 100 mm and is inverted by 3.50 s. At 3.60 s its rim is 360 mm high, centred 550 mm forward and 100 mm left. Release at 3.70 s.

## Preview props

The table and bowl appear only in pictures. For the wash preview, parent a Y-up bowl centred halfway between its base and rim to `gripL`. Use local translation (0.0094087, 0.0852578, 0.0763386) m and quaternion (-0.0255466, -0.1652431, -0.8106269, 0.5611829) in glTF XYZW order. Detach at frame 111, keeping the world transform.

## Art review

Four passes from the side, front and rear three-quarter views. I adjusted the lap contacts, the wiping angle and the hand landings. The original mitten shape limits the visible finger opening, and the mesh pinches inside the deeply folded knees and elbows.

Rebuild with `node blender.mjs make.py`.
