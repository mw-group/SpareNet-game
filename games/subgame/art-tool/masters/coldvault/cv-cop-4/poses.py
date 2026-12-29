rig.data.pose_position='POSE'
ad=rig.animation_data
if ad:
    for tr in ad.nla_tracks:tr.mute=True
def pose(action,t):
    act=bpy.data.actions[action]
    ad.action=act
    ad.action_slot=act.slots[0]
    f=float(act.frame_range[1])*t
    sc.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
def hold():
    return rig.matrix_world@rig.pose.bones['hold.R'].matrix
if stage=='check':
    for act in ('rifle-hold','rifle-fire','rifle-reload','stand-1','run-f'):
        pose(act,.4)
        print(act,hold(),'other',rig.pose.bones['hold.L'].matrix.translation)
def rifle():
    # Non-exported prop, local Y up, Z along barrel in Blender bone space.
    parent=bpy.data.objects.new('fitting',None);sc.collection.objects.link(parent)
    mats=[]
    for color in [(.023,.027,.032),(.055,.061,.07),(.034,.029,.024),(.11,.114,.117)]:
        m=bpy.data.materials.new('Prop');m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
        p.inputs['Roughness'].default_value=.44;p.inputs['Metallic'].default_value=.66 if len(mats) in [1,3] else .16
        mats.append(m)
    def block(x,y,z,w,h,l,m=0,ang=0,cyl=False,bev=3):
        pos=Vector((x,y,z))*.001
        if cyl:bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=w*.0005,depth=l*.001,location=pos)
        else:bpy.ops.mesh.primitive_cube_add(size=.001,location=pos)
        prop=bpy.context.object;prop.parent=parent
        if not cyl:prop.dimensions=(w*.001,h*.001,l*.001)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        prop.data.materials.append(mats[m]);prop.rotation_euler.x=radians(ang)
        b=prop.modifiers.new('chamfer','BEVEL');b.width=bev*.001;b.segments=2
    block(0,0,-5,32,113,43,2,16,bev=7)
    block(0,71,43,48,71,228,1,bev=7);block(0,35,99,41,26,68)
    block(0,50,-158,43,73,190,2,5,bev=12);block(0,48,-254,47,96,20,0,5,bev=5)
    block(0,82,-130,42,24,143,0,bev=7)
    block(0,72,228,53,60,160,2,bev=12)
    for i in range(11):block(0,73,161+i*12.5,56,62,6,0,bev=3)
    block(0,75,379,20,0,170,1,cyl=True)
    for z,w,l in [(309,40,26),(361,29,16),(432,25,15),(464,28,43)]:
        block(0,75,z,w,0,l,0,cyl=True)
    block(0,104,358,13,52,16);block(0,128,358,22,0,18,0,cyl=True)
    block(0,-26,105,36,137,58,0,-8,bev=5)
    for y in (-34,-76):block(0,y,106-(y+30)*.17,38,6,60,1,-8)
    block(0,12,45,16,7,61,0);block(0,25,66,15,28,7,1,8)
    block(0,111,57,28,10,205,0)
    for i in range(14):block(0,118,-37+i*14,24,5,7,1)
    block(0,127,5,35,16,58,1);block(0,146,0,41,0,69,0,cyl=True)
    block(0,146,24,46,0,14,1,cyl=True);block(0,146,-28,44,0,15,1,cyl=True)
    for s in (1,-1):
        block(24*s,82,10,6,23,116,0);block(27*s,84,-8,7,7,75,3)
    return parent
moments=['run-f','crouch-f','rifle-fire','rifle-reload','work','out-back','glad','stand-1']
timings=[.24,.29,.28,.625,.52,.52,.48,.33]
def frame(action,t,angle,name,w=300,h=340,up=4,fitprop=False):
    pose(action,t);gun.matrix_world=hold()
    bpy.context.view_layer.update()
    obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',vs)
    pts=vs.reshape(-1,3)
    if fitprop:pts=np.vstack([pts,np.array([gun.matrix_world@Vector(p) for p in [(0,.075,.501),(0,.03,-.265)]])])
    camera(angle,(0,0,0),1,w,h,up)
    mat=np.array(sc.camera.rotation_euler.to_matrix())
    pts=pts@mat
    d=pts.max(0)-pts.min(0);cen=(pts.min(0)+pts.max(0))*.5
    camera(angle,mat@cen,max(d[1],d[0]*h/w)*1.103,w,h,up);snap(name)
if stage=='action':
    gun=rifle()
    flat();sc.cycles.samples=1
    names=[]
    for i,act in enumerate(bpy.data.actions):
        names.append(act.name)
        t=timings[moments.index(act.name)] if act.name in moments else .38
        frame(act.name,t,(-38 if i%2 else 37),'act%02d'%i,268,302,7)
    open('tmp/act.txt','w').write('\n'.join(names))
if stage=='sheet':
    # All images in the contact sheet are renders of the re-imported GLB
    quality='draft' not in args
    samples=16 if quality else 3
    scale=2 if quality else 1
    sc.cycles.samples=samples
    sc.world.color=(.315,.346,.405)
    sc.view_settings.view_transform='Khronos PBR Neutral'
    for light in bpy.data.lights:
        light.energy*=.88
    rig.data.pose_position='REST'
    # Same skin shader and textures as in the delivery. Broad high key and low fill.
    studio_lights=list(bpy.data.lights)
    initial=[(l.energy,l.size) for l in studio_lights]
    for l,power,size in zip(studio_lights,[86,38,69,39],[2.6,3.2,1.92,2.4]):
        l.energy=power;l.size=size
    sc.world.color=(.40,.412,.438)
    sc.cycles.samples=24 if quality else 6
    for k,(angle,tilt,w,span,cy) in enumerate([(0,1.5,526,.337,-.005),(35,2,556,.342,.004),(180,7,518,.348,.006)]):
        camera(angle,(0,cy,1.624),span,w*scale,682*scale,tilt)
        snap('portrait'+str(k))
    for l,(power,size) in zip(studio_lights,initial):
        l.energy=power;l.size=size
    sc.cycles.samples=samples
    sc.world.color=(.315,.346,.405)
    def hero(flatpass=False):
        rig.data.pose_position='REST'
        k='diffuse' if flatpass else 'lit'
        for i,a in enumerate([0,90,180,-35]):
            camera(a,(0,0,.89),1.92,372*scale,744*scale,1.5)
            snap(k+str(i))
        camera(-18 if flatpass else -67,(0,0,1.558),.51,400*scale,744*scale,1)
        sc.cycles.samples=(4 if flatpass else 24) if quality else 4
        snap(k+'4')
    hero()
    rig.data.pose_position='POSE'
    gun=rifle()
    for i,act in enumerate(moments):
        usegun=act in ('rifle-fire','rifle-reload','stand-1')
        for child in gun.children:child.hide_render=not usegun
        sc.cycles.samples=10 if quality else 3
        frame(act,timings[i],[-56,56,-53,52,-45,55,26,-24][i],'pose%d'%i,400*scale,452*scale,[4,5,3,7,7,9,3,2][i],usegun)
    for child in gun.children:child.hide_render=True
    flat()
    hero(True)
