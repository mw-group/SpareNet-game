ad=arm.animation_data
sc.render.fps=24
for track in ad.nla_tracks: track.mute=True
def pose(name,f):
    ad.action=None
    arm.data.pose_position='POSE'
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    act=bpy.data.actions[name]
    ad.action=act
    ad.action_slot=act.slots[0]
    sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    cur=body.evaluated_get(deps)
    loc=np.empty(len(P)*3,'f');cur.data.vertices.foreach_get('co',loc)
    return loc.reshape(-1,3)
def test():
    for act in bpy.data.actions:
        clips=[]
        for f in range(1,int(act.frame_range[1])+1,1):
            pos=pose(act.name,f)
            clips.append(intersections(pos,T))
        worst=np.argmax(clips)
        print('ANIM',act.name,len(clips),'frames, peak crossings',max(clips))
        if max(clips):
            pos=pose(act.name,worst+1)
            intersections(pos,T,True)
def proof():
    for i,(name,frame,az) in enumerate([('cheer',10,0),('sit',13,45),('sit',13,90),('pick',8,30),('walk',5,45),('walk',5,168),('stand',1,0),('wave',23,0),('work',19,45),('talk',21,-25),('reel',14,-30)]):
        pose(name,frame)
        aim(cam,az,9,(0,0,.78),1.83,608,608)
        render('tmp/pose%d.png'%i)
if 'test' in args:test()
if 'pose' in args:proof()
