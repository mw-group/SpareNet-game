def play(anim,f):
    rig.data.pose_position='POSE'
    rig.animation_data.action=bpy.data.actions[anim]
    rig.animation_data.action_slot=bpy.data.actions[anim].slots[0]
    sc.frame_set(f)
    bpy.context.view_layer.update()
def grid(poses,name,width=1800,step=1.38,rows=2,tilt=0,scale=1.0):
    n=len(poses)//rows
    cells=[]
    for i,(anim,f,a) in enumerate(poses):
        play(anim,f)
        o=copy_mesh(a,0)
        co=np.array([o.matrix_world@v.co for v in o.data.vertices])
        cen=(co.max(0)+co.min(0))/2
        o.location+=Vector(((i%n-(n-1)*.5)*step,0,0))-Vector(cen.tolist())+Vector((0,sin(tilt),cos(tilt)))*((rows-1)*.5-i//n)*1.68
        cells.append(o)
    body.hide_render=True
    camera(n*step*scale,width,round(width*1.68*rows/(n*step)),(0,0,0),tilt)
    shot('tmp/'+name+'.png')
    for ob in cells:bpy.data.objects.remove(ob,do_unlink=True)
def review_anim():
    for o in list(sc.objects):
        if o.name.startswith("copy"):bpy.data.objects.remove(o,do_unlink=True)
    poses=[('run',4,25),('kick',5,38),('kick',6,95),('sprint',9,-48),('slide',12,40),('fall',19,140),('cheer',13,0),('sad',24,45),('idle',6,5),('pass',5,-25)]
    grid(poses,'poses',2020)
    grid(poses,'game',808,1.61,2,radians(38))
def scan():
    hist=Counter()
    for a in bpy.data.actions:
        worst=Counter();nums=Counter()
        for f in range(1,round(a.frame_range[1])+1):
            play(a.name,f)
            mesh=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            p=[v.co[:] for v in mesh.vertices]
            bvh=BVHTree.FromPolygons(p,F,all_triangles=True)
            pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])]
            tmp=Counter((C[i],C[j]) for i,j in pairs)
            hist.update(tmp)
            for k,vv in tmp.items():
                if worst[k]<vv:worst[k]=vv;nums[k]=f
        print(a.name,[(k,l,vv,nums[k,l]) for (k,l),vv in worst.most_common(14)])
    assert not hist, hist.most_common(25)
def closeup():
    for o in list(sc.objects):
        if o.name.startswith("copy"):bpy.data.objects.remove(o,do_unlink=True)
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    for a,x in zip([0,51,-70],[-.57,0,.57]):copy_mesh(a,x)
    camera(1.70,2100,920,(0,0,1.19))
    shot("tmp/close.png")
def audit_poses():
    poses=[]
    for j,(a,n,start,stop,angle) in enumerate([('sprint',5,3,11,50),('fall',5,4,24,85),('slide',5,3,19,51),('kick',5,2,10,72)]):
        poses.extend((a,round(f),angle) for f in np.linspace(start,stop,n))
    grid(poses,'contact',1800,1.82,4,0)
def field():
    # Eight simultaneous on-field silhouettes from 8 to 15 m down the view axis.
    for ob in list(sc.objects):
        if ob.name.startswith("copy"):bpy.data.objects.remove(ob,do_unlink=True)
    tilt=radians(36)
    camera(1,1344,478,(0,0,0),tilt)
    cam=sc.camera
    cam.data.type='PERSP'
    cam.data.lens=39
    cam.location=(0,0,0)
    poses=[('run',5,36),('pass',6,-55),('draw',5,171),('cheer',9,-18),
           ('sprint',4,-130),('kick',6,64),('idle',9,26),('slide',11,15)]
    for i,(a,f,r) in enumerate(poses):
        play(a,f)
        ob=copy_mesh(r,0)
        depth=8 if i<4 else 15
        ob.location=Vector(((i%4-1.5)*.212*depth,cos(tilt)*depth,-sin(tilt)*depth-.74))+Vector((0,sin(tilt),cos(tilt)))*(-.52 if i<4 else 1.05)
    shot('tmp/field.png')
