# Hook Arm · Side steps

3,196 triangles, 7 connected shells after welding UV seams per mesh, one embedded 1024 × 1024 JPEG. Mesh buffers, texture, skin weights and inverse binds match the reference byte for byte. The materials, nodes, bone hierarchy and rest transforms also match.

Only `walk-left` and `walk-right` are present. Both reimported in Blender at frames 0–30, 1.00 s at 30 fps. All 28 bones have linear keys. The root stays at the origin. The game supplies travel along exported X at 1.80 m/s.

Each foot covers 0.96 m then 0.84 m. I treated the right leg as the stiff one since the reference doesn't specify a side. It lifts less and stays on the ground longer in both loops.

## Playback checks

I sampled the exported skin 32 times per frame, including both ends. Distances below are in mm except for game travel. Slip is the largest 3D displacement of any sole vertex within a plant, including across the loop boundary, after adding game travel.

| Clip | Game X | Slip | Plant height error | Below floor | Hook clearance | Boot gap on X | Knee bend | Elbow bend |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `walk-left` | +1.80 m | 0.155 | 0.155 | 0.155 | 143 | 124 | 35–80° | 44–100° |
| `walk-right` | −1.80 m | 0.153 | 0.153 | 0.153 | 149 | 124 | 34–81° | 50–104° |

At least one sole stayed planted throughout. No knee or elbow reversed. The mesh check found zero nonadjacent triangle intersections at 241 poses per clip, including every frame and seven samples between frames. First and last channel values and skinned positions match exactly.

- `walk-left` reached 1.50°, 3.60° and 0.35° of yaw at the hips, chest and head. Seam velocity mismatch was 0.000 mm/s in translation and 0.008°/s in local rotation.
- `walk-right` reached 1.50°, 3.60° and 0.35° of yaw at the hips, chest and head. Seam velocity mismatch was 0.000 mm/s in translation and 0.008°/s in local rotation.

In a separate 0.16 s linear crossfade test with the start of `idle`, the deepest floor dip was 12.8 mm. All 81 samples in each direction passed the mesh intersection check.

## Visual review

I reviewed 12 evenly spaced poses per clip from the front, in profile and above and behind the 1.8 m hero at 2.5 m. The silhouette row shows movement phases. There are no held warnings, blows, HIT times or strike speeds.

The apron still reads as stiff in profile, particularly when the high knee lifts its outer corner.

Rebuild from this folder with `node blender.mjs make.py`. Use `node blender.mjs make.py proof` for the larger three-view strips in `tmp/glb.png`.
