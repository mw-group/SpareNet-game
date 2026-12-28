def moments(takes=None,prefix="act"):
    rig.data.pose_position='POSE'
    anim=rig.animation_data
    anim.use_nla=False
    for i,(name,fr,a,el) in enumerate(takes or [('wait',26,48,10),('lean',30,144,15),('air',6,-61,11),('stunt',12,100,28),('fall',32,15,4),('cheer',8,-23,10)]):
        anim.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        anim.action=bpy.data.actions[name]
        anim.action_slot=anim.action.slots[0]
        s.frame_set(fr)
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        points=[]
        for ob in ms:
            if ob.name not in ('frame','frame-light'):continue
            ob=ob.evaluated_get(dg)
            points.extend([ob.matrix_world@v.co for v in ob.data.vertices])
        rot=Matrix.Rotation(radians(a),3,'Z') @ Matrix.Rotation(radians(90-el),3,'X')
        pts=np.array([rot.transposed()@x for x in points])
        size=np.ptp(pts,0); center=rot@Vector((pts.min(0)+pts.max(0))/2)
        scale=max(size[0],1.6*size[1])*1.09
        print(name,fr,size)
        render('tmp/'+prefix+str(i),a,el,1280,800,scale,center)
