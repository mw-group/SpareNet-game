# Drive the imported action slots at their original sample rate (24 frames/s).
def pose(action,t):
    arm.data.pose_position='REST' if not action else 'POSE'
    if action:
        for tr in arm.animation_data.nla_tracks:tr.mute=True
        for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
        act=bpy.data.actions[action]
        arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0]
        f=t*act.frame_range[1]
        sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    return [v.co.copy()*1000 for v in ob.evaluated_get(dep).data.vertices]
if mode=='test':
    for a in bpy.data.actions:
        for t in [0,.4,.75]:
            pts=pose(a.name,t)
            print(a.name,t,tuple(round(q) for q in pts[215]))
            check(pts,a.name+str(t))
    pose('',0)
