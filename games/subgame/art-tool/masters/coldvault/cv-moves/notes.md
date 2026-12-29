# Canyon Vault / Patrol motion set

`cv-moves.glb` contains 42 actions on the supplied HD officer. Units are metres. The glTF model faces +Z with +Y up. The game moves the root.

## Model and checks

- **39,600 triangles**, one skinned mesh and **4 loose shells**. The counter joins coincident positions rounded to 0.001 mm to ignore UV and normal splits.
- **Six 4096 × 4096 maps**. Body and head each have base colour, tangent-space normal (+Y) and packed occlusion (R), roughness (G), metallic (B). Five quality-95 JPEGs and one RGBA PNG. The visor uses the head alpha.
- `audit.py` compared the result with `refs/cv-cop-1.glb`. All **40/40 joints**, names, parent links, joint order, local rest transforms and inverse bind matrices match exactly. Maximum rest translation and rotation error is zero. Every vertex, index, UV, normal, skin weight, material assignment and embedded image matches the HD reference. The supplied mesh and maps are used directly.
- Blender 5.1 reimported and played all **1,551 samples** across all 42 actions. Maximum joint position error against the packed tracks was 0.0063 mm. No camera, light, weapon, morph, vertex colour or Draco data is included.
- Compared with `out-low/cv-moves.glb`, all 42 action names, channel targets, sample times, loop flags, speeds and events match. 13 clips also have identical key values. I refit the remaining keys to the HD figure.
- I adjusted leg and hip motion for sole contact, the kneeling pad and the four falls. I eased wrist bends in six carbine clips, the pistol reload, the draw and the knife cut. Across the firearm clips, the grip, stock and muzzle test points moved by at most 0.0008 mm from their original positions at the stored keys.

## Playback

- 30 Hz, linear glTF samplers, exact fractional endpoints for 0.15, 0.35 and 0.45 s. Each of the **25 loops** repeats its first sample exactly at the end. Skip that last sample on repeat. Jump, air and land share a suspension pose. Fire, reload, draw and knife-cut end on the matching grip. The four falls settle to a fixed final pose.
- Apply travel in the named direction. The ladder climbs 30 cm rungs at 0.50 m/s. Both fire clips take 0.15 s. `draw` draws the pistol. `throw` releases at **0.250 s**, stored in animation extras.
- Apply weapon rotations in model space from `chest` through head and hands. Preserve hips, spine and legs. Column four of each moving gait shows this overlay. For `aim-up` and `aim-down`, premultiply the held pose's model-space rotations by the rest-relative offsets, preserving bone lengths. Spine and chest add 47°, neck and clavicles complete the ±60° sight line. Each is one pose shown from four angles.
- Mount the supplied carbine at identity under `hold.R`. The 20 cm pistol, blade, thrown object and drill are test attachments. The game handles magazine changes and tool interaction.

## Foot contact

Maximum stance slip at 30 Hz was **0.0277 cm** in `crouch-f`. Including glTF interpolation at 120 Hz, the largest was **0.690 cm** in `run-r`.

The test skins both boot soles, adds travel, and checks across the loop seam. It measures the largest horizontal separation of the same vertex while it stays within 2 mm of the lowest part of a planted sole. This allows heel-to-toe roll. Ladder contacts use 3D distance on a fixed rung. Dashes mark actions with no travel speed. Times are rounded to milliseconds.

| Action | Seconds | Loop | m/s | Slip at 30 Hz (cm) |
|---|---:|:---:|---:|---:|
| `idle` | 3.2 | yes | 0.00 | — |
| `walk-f` | 0.8 | yes | 1.90 | 0.0253 |
| `walk-b` | 0.8 | yes | 1.90 | 0.0253 |
| `walk-l` | 0.533 | yes | 1.90 | 0.0245 |
| `walk-r` | 0.533 | yes | 1.90 | 0.0245 |
| `run-f` | 0.533 | yes | 5.00 | 0.0231 |
| `run-b` | 0.533 | yes | 5.00 | 0.0232 |
| `run-l` | 0.533 | yes | 5.00 | 0.0232 |
| `run-r` | 0.533 | yes | 5.00 | 0.0232 |
| `crouch` | 3 | yes | 0.00 | — |
| `crouch-f` | 0.733 | yes | 1.50 | 0.0277 |
| `crouch-b` | 0.733 | yes | 1.50 | 0.0277 |
| `crouch-l` | 0.533 | yes | 1.50 | 0.0204 |
| `crouch-r` | 0.533 | yes | 1.50 | 0.0204 |
| `jump` | 0.35 | no | 0.00 | — |
| `air` | 0.8 | yes | 0.00 | — |
| `land` | 0.3 | no | 0.00 | — |
| `ladder` | 1.2 | yes | 0.50 | 0.0003 |
| `rifle-hold` | 2 | yes | 0.00 | — |
| `rifle-fire` | 0.15 | no | 0.00 | — |
| `rifle-reload` | 2.4 | no | 0.00 | — |
| `pistol-hold` | 2 | yes | 0.00 | — |
| `pistol-fire` | 0.15 | no | 0.00 | — |
| `pistol-reload` | 1.9 | no | 0.00 | — |
| `knife-hold` | 2 | yes | 0.00 | — |
| `knife-cut` | 0.45 | no | 0.00 | — |
| `throw` | 0.6 | no | 0.00 | — |
| `carry-low` | 0.533 | yes | 0.00 | — |
| `draw` | 0.5 | no | 0.00 | — |
| `aim-up` | 0 | pose | 0.00 | — |
| `aim-down` | 0 | pose | 0.00 | — |
| `work` | 2 | yes | 0.00 | — |
| `hit-front` | 0.35 | no | 0.00 | — |
| `hit-back` | 0.35 | no | 0.00 | — |
| `out-front` | 1.433 | no | 0.00 | — |
| `out-back` | 1.533 | no | 0.00 | — |
| `out-side` | 1.4 | no | 0.00 | — |
| `out-crouch` | 1.267 | no | 0.00 | — |
| `glad` | 2.5 | yes | 0.00 | — |
| `lost` | 2.5 | yes | 0.00 | — |
| `stand-1` | 4 | yes | 0.00 | — |
| `stand-2` | 4 | yes | 0.00 | — |

## Limitations

At 120 Hz the sole can dip 8.9 mm below the ground between run keys. The grouped glove fingers limit magazine contact. The other seven characters were available only in the lineup image.

## Rebuild

Run `node blender.mjs make.py` in this directory. The two reference GLBs and motion scripts rebuild the asset. The earlier GLB in `out-low` is used only for comparison. Blender renders both the lit and emission views. System Python with Pillow and NumPy sets the type and projects contact shadows for the sheet. Run `node blender.mjs make.py -- verify` to check the saved build.
