from mathutils import Matrix
actions={a.name:a for a in bpy.data.actions}
def pose(name,frame):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    ad.action=actions[name]
    ad.action_slot=actions[name].slots[0]
    sc.frame_set(frame)
    bpy.context.view_layer.update()
pairs=[("idle",5),("walk",6),("attack",10),("hit",6),("melt",15),("rise",23)]
def points():
    tf={b.name:np.array(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones}
    pp=np.hstack([verts*.001,np.ones((len(verts),1))])
    return sum((pp@t.T)[:,:3]*np.array([w.get(k,0) for w in W])[:,None] for k,t in tf.items())*1000
def audit():
    for act,a in actions.items():
        nc=Counter()
        for frame in range(1,1+int(a.frame_range[1])):
            pose(act,frame);posed=points()
            t=BVHTree.FromPolygons(posed.tolist(),faces.tolist(),all_triangles=True)
            hits=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
            nc.update((CH[i],CH[j]) for i,j in hits)
            if frame in [1,int(a.frame_range[1]//2),int(a.frame_range[1])]:
                print(act,frame,'bounds',posed.min(0).round(),posed.max(0).round(),len(hits),[(F[i],F[j]) for i,j in hits[:3]])
        print(act,nc)
def snapshots(pp):
    out=[]
    for i,(name,frame,ang,xx,yy) in enumerate(pp):
        if name=='rest':
            rig.data.pose_position='REST'
            bpy.context.view_layer.update()
        else:pose(name,frame)
        for o in obs:
            data=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            copy=bpy.data.objects.new('shot',data)
            sc.collection.objects.link(copy)
            copy.location=(xx,0,yy)
            copy.rotation_euler.z=ang*pi/180
            out.append(copy)
    for ob in obs:ob.hide_render=True
    return out
def strip(pairs):
    pp=[(a,b,ang,(i-2.5)*1.52,0) for i,((a,b),ang) in enumerate(zip(pairs,[0,-31,8,21,68,-32]))]
    arr=snapshots(pp)
    cam_render('pose.png',[],[],2220,566,9.12,.9,.085)
if 'motion' in args:
    audit()
    strip(pairs)
