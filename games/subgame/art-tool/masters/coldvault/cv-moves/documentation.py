from pathlib import Path
import json

def notes():
    metrics=json.loads(Path('tmp/report.json').read_text())
    playback=json.loads(Path('tmp/playback.json').read_text())
    assert len(playback)==42 and sum(r['frames'] for r in playback)==metrics['samples']
    error=1000*max(r['max_joint_error'] for r in playback)
    table='\n'.join(metrics['table'])
    comparison=''
    if metrics['changes'] or metrics['unchanged']:
        comparison=f"""- Compared with `out-low/cv-moves.glb`, all 42 action names, channel targets, sample times, loop flags, speeds and events match. {metrics['unchanged']} clips also have identical key values. I refit the remaining keys to the HD figure.
- I adjusted leg and hip motion for sole contact, the kneeling pad and the four falls. I eased wrist bends in six carbine clips, the pistol reload, the draw and the knife cut. Across the firearm clips, the grip, stock and muzzle test points moved by at most {1000*metrics['max_hand']:.4f} mm from their original positions at the stored keys.
"""
    summary=f"""# Canyon Vault / Patrol motion set

`cv-moves.glb` contains 42 actions on the supplied HD officer. Units are metres. The glTF model faces +Z with +Y up. The game moves the root.

## Model and checks

- **{metrics['triangles']:,} triangles**, one skinned mesh and **{metrics['shells']} loose shells**. The counter joins coincident positions rounded to 0.001 mm to ignore UV and normal splits.
- **Six 4096 × 4096 maps**. Body and head each have base colour, tangent-space normal (+Y) and packed occlusion (R), roughness (G), metallic (B). Five quality-95 JPEGs and one RGBA PNG. The visor uses the head alpha.
- `audit.py` compared the result with `refs/cv-cop-1.glb`. All **40/40 joints**, names, parent links, joint order, local rest transforms and inverse bind matrices match exactly. Maximum rest translation and rotation error is zero. Every vertex, index, UV, normal, skin weight, material assignment and embedded image matches the HD reference. The supplied mesh and maps are used directly.
- Blender 5.1 reimported and played all **{metrics['samples']:,} samples** across all 42 actions. Maximum joint position error against the packed tracks was {error:.4f} mm. No camera, light, weapon, morph, vertex colour or Draco data is included.
{comparison}
## Playback

- 30 Hz, linear glTF samplers, exact fractional endpoints for 0.15, 0.35 and 0.45 s. Each of the **{metrics['count']} loops** repeats its first sample exactly at the end. Skip that last sample on repeat. Jump, air and land share a suspension pose. Fire, reload, draw and knife-cut end on the matching grip. The four falls settle to a fixed final pose.
- Apply travel in the named direction. The ladder climbs 30 cm rungs at 0.50 m/s. Both fire clips take 0.15 s. `draw` draws the pistol. `throw` releases at **0.250 s**, stored in animation extras.
- Apply weapon rotations in model space from `chest` through head and hands. Preserve hips, spine and legs. Column four of each moving gait shows this overlay. For `aim-up` and `aim-down`, premultiply the held pose's model-space rotations by the rest-relative offsets, preserving bone lengths. Spine and chest add 47°, neck and clavicles complete the ±60° sight line. Each is one pose shown from four angles.
- Mount the supplied carbine at identity under `hold.R`. The 20 cm pistol, blade, thrown object and drill are test attachments. The game handles magazine changes and tool interaction.

## Foot contact

Maximum stance slip at 30 Hz was **{metrics['worst']:.4f} cm** in `{metrics['worst_name']}`. Including glTF interpolation at 120 Hz, the largest was **{metrics['between']:.3f} cm** in `{metrics['between_name']}`.

The test skins both boot soles, adds travel, and checks across the loop seam. It measures the largest horizontal separation of the same vertex while it stays within 2 mm of the lowest part of a planted sole. This allows heel-to-toe roll. Ladder contacts use 3D distance on a fixed rung. Dashes mark actions with no travel speed. Times are rounded to milliseconds.

| Action | Seconds | Loop | m/s | Slip at 30 Hz (cm) |
|---|---:|:---:|---:|---:|
{table}

## Limitations

At 120 Hz the sole can dip {1000*metrics['deepest']:.1f} mm below the ground between run keys. The grouped glove fingers limit magazine contact. The other seven characters were available only in the lineup image.

## Rebuild

Run `node blender.mjs make.py` in this directory. The two reference GLBs and motion scripts rebuild the asset. The earlier GLB in `out-low` is used only for comparison. Blender renders both the lit and emission views. System Python with Pillow and NumPy sets the type and projects contact shadows for the sheet. Run `node blender.mjs make.py -- verify` to check the saved build.
"""
    Path('out/notes.md').write_text(summary)
