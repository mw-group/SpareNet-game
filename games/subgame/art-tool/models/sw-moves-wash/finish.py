# Round-trip import, independent of the custom GLB evaluator.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
props=bpy.ops.import_scene.gltf.get_rna_type().properties.keys()
options={'disable_bone_shape':True} if 'disable_bone_shape' in props else {}
bpy.ops.import_scene.gltf(filepath=os.path.abspath(destination),**options)
actions={action.name:tuple(action.frame_range) for action in bpy.data.actions}
arm=bpy.data.objects['sw-human']
print('Reimport',actions, len(arm.data.bones), list(bpy.data.objects.keys()))
assert set(arm.data.bones.keys())==set(bones)
assert set(actions)==set(lengths)
assert all(abs(a)<.001 and abs(b-150)<.001 for a,b in actions.values())
# Some builds add a bone display object on import. Verify the actual skin
# and all meshes in the GLB, disregarding Blender's custom pose shapes.
shapes={p.custom_shape for p in arm.pose.bones if p.custom_shape}
print('Rig displays',shapes)
assert {o.name for o in bpy.context.scene.objects if o not in shapes}=={'sw-human','body'}
assert [o['name'] for o in current.nodes if 'mesh' in o]==['body']
for n in cloth_names:
    b=arm.data.bones[n]
    print(n,b.head_local[:],b.parent.name)
    assert b.parent.name==bones[n][0] and norm(np.array(b.head_local)-flip@bones[n][1])<2e-5
def numbers(seq):
    return '('+', '.join(f'{a:.7f}' for a in seq)+')'
d=info['wash']
with open('out/notes.md','w') as note:
    note.write(f"""# Bowl wash

{len(body['F']):,} triangles · 1 connected body shell · 0 loose pieces · 1024 × 1024 JPEG. The original mesh buffers, weights, texture and 28 bind matrices are unchanged. The four new cloth joints have zero rest roll and no skin weights. Only the body and armature are exported.

## Playback checks

Both actions run for 5.00 s at 30 fps, with linear keys on all 32 joints. Measurements cover every frame and the extra samples in fast arcs. Turns compare successive whole frames. Blender 5.1 reimported both actions at frames 0–150.

| Action | Samples | Foot slip, mm | Below floor, mm | Knees, ° | Elbows, ° | Peak local turn, ° | Peak world turn, ° |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

- Root travel is zero. The nearest leg or foot stays {1000*d['clearance']:.1f} mm behind the table. All four cloth segments clear the body and floor. The front fold lies along the right thigh.
- **sit-table** closes with identical keys on either side of the seam, 0 mm displacement and 0 m/s velocity mismatch. The head dips 2.00°.
- **wash** uses the seated endpoints for the legs, hips, spine and chest, with 0 mm mismatch. The armed stance is excluded. The wiping hand completes {d['rounds']:.2f} turns from 0.40 to 2.30 s. Right and left hands settle at 2.70 and 4.10 s, with under 0.001 mm of subsequent knuckle drift.
- The bowl rises 100 mm and is inverted by 3.50 s. At 3.60 s its rim is 360 mm high, centred 550 mm forward and 100 mm left. Release at 3.70 s.

## Preview props

The table and bowl appear only in pictures. For the wash preview, parent a Y-up bowl centred halfway between its base and rim to `gripL`. Use local translation {numbers(d['loc'])} m and quaternion {numbers(d['quat'])} in glTF XYZW order. Detach at frame 111, keeping the world transform.

## Art review

Four passes from the side, front and rear three-quarter views. I adjusted the lap contacts, the wiping angle and the hand landings. The original mitten shape limits the visible finger opening, and the mesh pinches inside the deeply folded knees and elbows.

Rebuild with `node blender.mjs make.py`.
""")
