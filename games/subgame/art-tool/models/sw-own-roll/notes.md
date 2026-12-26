# Long weapon rolls

3,754 triangles · 1 continuous shell · 0 loose pieces · 1024 × 1024 embedded JPEG

Body geometry, skin weights, UVs, normals, original bind matrices and JPEG match `sw-body.glb` byte for byte. The four cloth bones are unweighted. All 32 bones have linear keys in each action. Weapons appear only in the previews and checks.

## Playback checks

Each roll spans frames 0–18.6 at 30 fps (0.620 s). Samples include every key, midpoints and 0.05-frame intervals. Heights give minimum clearance above the floor.

| Action | Keys per track | Samples | Slip mm | Body mm | Weapon mm | Knees | Elbows | Peak turn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| great-roll | 282 | 844 | 0.79 | -5.6 | +68.7 | 16.6–108.5° | 27.2–124.1° | 130.7° |
| maul-roll | 243 | 766 | 0.79 | -2.9 | +0.3 | 42.3–107.4° | 70.6–139.9° | 114.1° |
| pole-roll | 243 | 766 | 0.79 | -4.2 | +307.6 | 44.2–107.5° | 87.5–145.2° | 103.6° |

The root stays at rest. Slip measures the worst sole displacement after adding 3.60 m of uniform travel. The right foot plants on frames 0–0.63 and 13.69–18.6, the left on 0–2.65 and 16.85–18.6. I opened the airborne tuck for clearance and adjusted the foot targets for the wider great-sword stance.

These one-shots match the first pose of their respective ready clips at both ends within 0.001 mm and 0.001°. Peak turns are local, measured over one frame. Each peak is on a grip control, within the roll exemption.

The great sword stays within 0.04° of the leftward horizontal from 0.080 to 0.420 s. The maul rim comes within 1 mm of the ground at 0.467 s, just after the right foot. The full pole stays 0.308–0.592 m off the floor from 0.080 to 0.440 s.

The second fist stays within 0.37 mm of the handle axis during the tuck. Blender found no weapon intersections outside the holding hands. The cloth guides clear the legs and back. The lowest guide reaches -5.9 mm relative to the floor.

## Art review

I reviewed four passes from the side, front and rear three-quarter view. The great sword’s overhead draw still looks rushed in slow motion. It has 80 ms to clear the rear guard and reach the crosswise hold.
