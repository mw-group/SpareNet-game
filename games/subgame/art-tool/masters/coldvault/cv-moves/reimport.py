"""Replay every exported sample with Blender 5.1's glTF importer and armature modifier."""
def replay():
    scene=bpy.context.scene
    rig=bpy.data.objects['Armature']
    model=bpy.data.objects['body']
    rig.animation_data_clear()
    player=rig.animation_data_create()
    poses=[rig.pose.bones[n] for n in names]
    coords=np.empty(len(model.data.vertices)*3,dtype='f')
    rows=[];max_err=0
    for a in spec:
        action=bpy.data.actions[a]
        player.action=None
        for bone in poses:bone.matrix_basis=M.Identity(4)
        player.action=action
        player.action_slot=action.slots[0]
        z=[];errors=[]
        for k,tick in enumerate(log[a]['ticks']):
            f=action.frame_range[0]+tick
            scene.frame_set(math.floor(f),subframe=f%1)
            expected=packed(a,k)
            evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            err=max((evaluated.pose.bones[n].head-expected.p[n]).length for n in names)
            assert err<.00005,(a,k,err)
            errors.append(err)
            mesh=model.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            mesh.vertices.foreach_get('co',coords)
            assert np.isfinite(coords).all()
            z.append(float(coords[2::3].min()))
        max_err=max(max_err,max(errors))
        if a!='ladder':assert min(z)>-.0001,(a,min(z))
        if a.startswith('out-'):assert abs(z[-1])<.0001,(a,z[-1])
        rows.append(dict(name=a,frames=len(z),max_joint_error=max(errors),ground_range=[min(z),max(z)]))
    print('Replayed',sum(row['frames'] for row in rows),'samples in Blender. Maximum joint error in mm',max_err*1000)
    Path('tmp/playback.json').write_text(json.dumps(rows,indent=2))
replay()
