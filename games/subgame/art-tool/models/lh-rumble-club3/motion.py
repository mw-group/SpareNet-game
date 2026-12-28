def show(act,fr):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    for tr in ad.nla_tracks: tr.mute=True
    ad.action=bpy.data.actions[act]
    if ad.action.slots:ad.action_slot=ad.action.slots[0]
    s.frame_set(fr)
    bpy.context.view_layer.update()
def snap(act,fr,angle,name,w=320,r=360,tilt=.09):
    show(act,fr)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    coords=np.array([v.co[:] for v in ev.data.vertices])
    center=(coords.min(0)+coords.max(0))/2
    direction=np.array([math.cos(angle),math.sin(angle),0])
    up=np.array([-math.sin(angle)*math.sin(tilt),math.cos(angle)*math.sin(tilt),math.cos(tilt)])
    b=np.column_stack((direction,up))
    flat=coords@b
    delta=flat.max(0)-flat.min(0)
    center+=b@((flat.max(0)+flat.min(0))/2-center@b)
    h=max(delta[1],delta[0]*r/w)
    render(name,angle,center=center,h=h*1.08,w=w,r=r,tilt=tilt)
    return np.round([*delta,coords[:,2].min()],3)
if 'preview' in args:
    for n,action in enumerate(bpy.data.actions):
        for i,fr in enumerate(np.linspace(*action.frame_range,7,endpoint=False)):
            if n in (0,1,2): angle=-.26
            elif n in (4,6):angle=.93 if i%2==0 else -2.6
            else:angle=.4
            print('view',n,action.name,round(fr),snap(action.name,round(fr),angle,'mom%d%d'%(n,i),260,290))
if 'test' in args or not args:
    from collections import Counter
    for act in bpy.data.actions:
        touched=Counter()
        for i in range(1,round(act.frame_range[-1])+1):
            show(act.name,i)
            ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            bad=collisions([v.co for v in ev.data.vertices])
            touched.update(bad.keys())
        print(act.name, 'frame count with contact by region',dict(touched))
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
