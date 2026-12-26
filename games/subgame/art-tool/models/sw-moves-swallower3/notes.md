# Swallower of Weights

The two 30 fps clips use all 35 bones and linear keys. Root travel is zero. The static data matches `refs/sw-swallower.glb` byte for byte, including its 1024 × 1024 JPEG. The heavy mesh has 6,796 triangles and 13 closed shells. The light mesh has 5,960 triangles and 13 closed shells. Total 12,756 triangles.

| Clip | Length | STEP | HIT | Peak strike speed |
|---|---|---|---|---|
| bellyfall | 3.50 s | 2.4 m at 1.05–1.40 s | 1.35–1.50 s | 24.70 m/s at 1.383–1.392 s |
| light-drop | 3.90 s | 5 m at 0.50–1.45 s | 1.75–1.88 s | 28.12 m/s at 1.733–1.742 s |

All original timestamps remain. Keys through 0.92 / 1.40 s and from frames 40 / 52 onward match the source clips exactly, including HIT and recovery. The gulp raises the hips 0.200 m and increases total height 0.201 m. Heels clear 0.93 m, head pitch goes from -36° to +26°, and all three local belly scales reach 0.88.

The drop opens to **3.00×** its tucked width in the sheet view. The camera is 2 m behind the 1.8 m hero at 2.25 m eye level. The hero stands 2.5 m ahead of the boss. Preview lift places the hips 4.37 m above his head. The effect depends on perspective. Actual span goes from 4.30 to 6.65 m.

## Playback checks

I sampled the exported skin at quarter frames and every key, adding linear STEP travel. Speeds track the front quarter of the lower belly and chest respectively, without preview lift. Both peaks match the originals. The light chest brakes at HIT, with peak speed in the incoming half-frame.

| Test | bellyfall | light-drop |
|---|---|---|
| Planted sole or toe drift | 2.70 mm maximum | No planted interval |
| Lowest vertex, whole clip | -2.2 mm | -112.6 mm |
| Lowest vertex, cue through first HIT key | -0.002 mm | 2.000 mm |
| Signed elbow bend | 1.1–79.7° | 11.5–81.0° |
| Signed knee bend | 1.3–102.2° | 21.1–119.8° |
| Endpoint position gap | 0.00 mm | 0.00 mm |
| Max endpoint velocity difference | 1.57 m/s | 3.28 m/s |

**Remaining issues.** Both attacks are one-shots. Their endpoint speeds differ if looped. The original light takeoff puts the left foot 112.6 mm below local floor at 0.40 s, exceeding the 15 mm limit. Triangle tests by dominant bone also find a left thigh fold against the torso at frames 6.75–7.25. I kept those early keys intact. Neither edited section has a limb–trunk intersection or a reversed hinge.

Rebuild with `node blender.mjs make.py`. Full-size front, side and player-view strips are in `tmp/strips-*.png`.
