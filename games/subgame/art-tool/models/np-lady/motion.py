# The bind pose is upright in Z. Compose each movement in model space then
# factor it into local rotations of the freely exportable FK skeleton.
rad=pi/180
def T(x,y,z):return Matrix.Translation(Vector((x,y,z)))
def R(axis,a):return Matrix.Rotation(rad*a,4,axis)
def around(p,rot):
    return T(*p)@rot@T(*(-Vector(p)))
def tilt(p,axis,deg):return around(p,R(axis,deg))
def ease(t):
    t=min(1,max(0,t))
    return t*t*t*(t*(t*6-15)+10)
skel=bpy.data.armatures.new('Singer')
rig=bpy.data.objects.new('Singer',skel)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
body.select_set(False)
bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(name,p,q,parent=None):
    eb=skel.edit_bones.new(name)
    eb.head=p;eb.tail=q
    if parent:eb.parent=skel.edit_bones[parent]
    bones[name]=Vector(p),Vector(q),parent
bone('hips',(0,0,.925),(0,0,1.085))
bone('spine',(0,0,1.085),(0,0,1.265),'hips')
bone('chest',(0,0,1.265),(0,-.006,1.453),'spine')
bone('neck',(0,-.006,1.453),(0,-.018,1.539),'chest')
bone('head',(0,-.018,1.539),(0,-.027,1.702),'neck')
def suffix(s):return '.L' if s==1 else '.R'
for s in (1,-1):
    d=suffix(s)
    clav=(s*.035,0,1.419);ac=loc(s*81,0,197);el=loc(s*95,8,333)
    wr=loc(s*111,-27-s*4,452)
    bone('shoulder'+d,clav,ac,'chest')
    bone('upper_arm'+d,ac,el,'shoulder'+d)
    bone('forearm'+d,el,wr,'upper_arm'+d)
    bone('hand'+d,wr,loc(110*s,-53-7*s,547),'forearm'+d)
    hip=(s*.069,0,.925);kn=(s*.069,-.092,.493);an=(s*.069,0,.076)
    bone('thigh'+d,hip,kn,'hips')
    bone('shin'+d,kn,an,'thigh'+d)
    bone('foot'+d,an,(s*.069,-.149,.033),'shin'+d)
    bone('gown'+d,(s*.103,0,.935),(s*.143,0,.042),'hips')
bpy.ops.object.mode_set(mode='OBJECT')
for b in bones:body.vertex_groups.new(name=b)
body.parent=rig
mod=body.modifiers.new('Performance','ARMATURE')
mod.object=rig
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return (3-2*t)*t*t
def blend(a,b,t):
    return {n:a.get(n,0)*(1-t)+b.get(n,0)*t for n in set(a)|set(b)}
def weights(tag,x,y,h):
    s=1 if x>=0 else -1;d=suffix(s)
    if tag=='head':return {'head':1}
    if tag=='neck':
        t=smooth(127,142,h)
        return {'head':.74*(1-t),'neck':.26+.5*t,'chest':.24*t}
    neck=smooth(166,137,h)*smooth(48,18,abs(x))
    ch=smooth(351,249,h)
    bodyw={'spine':1-ch,'chest':ch*(1-neck),'neck':ch*neck}
    if tag=='dress':
        hip=smooth(326,436,h)
        w={'hips':hip,'spine':1-hip}
        if h>436:
            # The full skirt stays off both shins. Directional influence of
            # the legs pushes the silk out at the knee and at the shoe tip.
            k=smooth(436,730,h)
            side=smooth(-90,90,x)
            panel={'gown.L':side,'gown.R':1-side}
            w=blend({'hips':1},panel,k)
            leg=.24*smooth(448,622,h)*smooth(849,652,h)*smooth(18,83,abs(x))*(.59+.41*smooth(60,-57,y))
            if h<=645:
                return blend(w,{'thigh'+d:1},leg)
            if h<890:
                return blend(w,{'shin'+d:1},leg*.76)
            shoe=.095*smooth(894,985,h)*smooth(0,82,abs(x))*(.48+.52*smooth(30,-90,y))
            return blend(w,{'foot'+d:1},shoe)
        return w
    if tag.startswith('arm') or tag.startswith('hand'):
        f=smooth(293,374,h)
        hand=smooth(423,481,h)
        return {'upper_arm'+d:1-f,'forearm'+d:f*(1-hand),'hand'+d:f*hand}
    if tag in ('stole','chest','bodice'):
        q=smooth(50,102,abs(x))*(1-.74*smooth(32,93,abs(y)))
        arm=smooth(187,296,h)
        bodyw=blend(bodyw,{'shoulder'+d:1-arm,'upper_arm'+d:arm},q)
    return bodyw
for i,(tag,p) in enumerate(zip(tags,V)):
    w={k:v for k,v in weights(tag,*p).items() if v>1e-6}
    assert len(w)<=4,(i,w)
    for name,val in w.items():body.vertex_groups[name].add([i],val/sum(w.values()),'REPLACE')

durations={'stand':120,'walk':36,'turn':90,'bow':75}
def plant(D,s,t):
    # Half a period in support at exactly .8 m/s. A cubic Hermite carries
    # the foot forward and matches stance velocity at both ends.
    d=suffix(s)
    th,sh,ft='thigh'+d,'shin'+d,'foot'+d
    h,k=bones[th][:2];a=bones[ft][0]
    L1,L2=(k-h).length,(a-k).length
    u=(t+(0 if s>0 else .5))%1
    q=max(0,2*u-1)
    y=.96*u-.24-.96*q*q*(3-2*q)
    z=.058*sin(pi*q)**2
    toe=Vector((s*.069,y,a.z+z))
    H=D['hips']@h
    direction=toe-H
    length=direction.length
    assert length<L1+L2, (length,L1+L2,u)
    direction.normalize()
    forward=Vector((0,-1,0));forward=(forward-direction*direction.dot(forward)).normalized()
    l=(length**2+L1**2-L2**2)/(2*length)
    K=H+direction*l+forward*sqrt(max(0,L1**2-l*l))
    def align(a,b,c,d):
        return T(*c)@(b-a).rotation_difference(d-c).to_matrix().to_4x4()@T(*(-a))
    D[th]=align(h,k,H,K)
    D[sh]=align(k,a,K,toe)
    D[ft]=T(*(toe-a))@tilt(a,'X',9*sin(2*pi*q)*sin(pi*q))
    ripple=sin(tau*u-.98)
    D['gown'+d]=T(.008*sin(tau*t-.41),-.022*ripple,.0026*(1-cos(2*tau*t)))@tilt((0,0,.82),'Z',1.8*sin(tau*t-.41))
def choreography(act,t):
    p=t*tau
    walk=act=='walk';still=act=='stand'
    bow=ease(t/.43)-ease((t-.54)/.46) if act=='bow' else 0
    nod=ease(t/.38)-ease((t-.57)/.43) if act=='bow' else 0
    turn=ease((t-.057)/.801) if act=='turn' else 0
    lift=.5-.5*cos(p) if still else 0
    sway=sin(p)*.013 if walk else 0
    dip=(-.006-.027*cos(p)**2) if walk else 0
    pelvis=T(sway,0,dip)@R('Z',-3.5*cos(p) if walk else 0)
    D={'hips':pelvis}
    def pose(n,ax=0,ay=0,az=0):
        pt,_,par=bones[n]
        D[n]=D[par]@around(pt,R('Z',az)@R('Y',ay)@R('X',ax))
    pose('spine',bow*12.5-lift*.55,(-1.55*sin(p) if walk else 0),4.5*cos(p) if walk else 0)
    pose('chest',bow*4.5-lift*.88,0,1.9*cos(p) if walk else 0)
    D['chest']=T(0,-.0022*lift,.0038*lift)@D['chest']
    pose('neck',nod*3.5+lift*.38,0,-26*turn+(-1.6*cos(p) if walk else 0))
    pose('head',nod*6.1+lift*.77,0,-44*turn+(-1.3*cos(p) if walk else 0))
    for s in (1,-1):
        d=suffix(s)
        if walk:plant(D,s,t)
        else:
            for n in ('gown','foot','shin','thigh'):D[n+d]=Matrix.Identity(4)
        swing=s*cos(p-.23) if walk else 0
        pose('shoulder'+d,0,-s*.56*lift,swing*.5)
        pose('upper_arm'+d,5.6*swing-12.3*bow+1.34*lift,-s*(1.35*bow+(1.8 if walk else 0)))
        pose('forearm'+d,1.85*swing-1.4*bow-(1.8 if walk else 0))
        pose('hand'+d,(s*1.9*sin(p-.28) if walk else 0)-1.1*bow)
    return D
actions={}
def activate(act,frame):
    rig.animation_data.action=actions[act]
    scene.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()
rig.animation_data_create()
rests={n:b.matrix_local.copy() for n,b in skel.bones.items()}
for act,count in durations.items():
    action=bpy.data.actions.new(name=act)
    actions[act]=action
    action.use_fake_user=True
    rig.animation_data.action=action
    for frame in range(count+1):
        D=choreography(act,frame/count)
        for name,(_,_,parent) in bones.items():
            pb=rig.pose.bones[name]
            M=D[parent].inverted()@D[name] if parent else D[name]
            pb.matrix_basis=rests[name].inverted()@M@rests[name]
            pb.scale=(1,1,1)
            pb.keyframe_insert(data_path='location',frame=frame,group=name)
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
    print(act,action.frame_range[:])
scene.frame_start=0;scene.frame_end=120
activate('stand',0)
def sweep():
    deps=bpy.context.evaluated_depsgraph_get()
    for act,n in durations.items():
        worst=0;contacts=[];ground=1;sample=None
        for i in range(0,n+1,1 if act!='stand' else 4):
            activate(act,i)
            ev=body.evaluated_get(deps)
            mesh=ev.data
            err=crossings(mesh,False)
            ground=min(ground,min(p.co.z for p in mesh.vertices))
            if len(err)>worst:
                worst=len(err);sample=[(tuple(mesh.loop_triangles[a].vertices),tuple(mesh.loop_triangles[b].vertices)) for a,b in err]
            if len(err):contacts.append(i)
        print('sweep',act,'ground',round(ground,6),'contacts',contacts,'worst',worst)
        if worst>0: print(sample[:6])
    activate('stand',0)
sweep()
def export():
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True);rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(root/'out/np-lady.glb'),export_format='GLB',
        use_selection=True,export_yup=True,export_draco_mesh_compression_enable=False,
        export_animations=True,export_animation_mode='ACTIONS',export_frame_range=False,
        export_force_sampling=True,export_frame_step=1,export_optimize_animation_size=False,
        export_skins=True,export_morph=False,export_normals=True,export_texcoords=True,
        export_cameras=False,export_lights=False,export_image_format='AUTO')
    raw=Path('out/np-lady.glb').read_bytes()
    gl=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    print(gl['images'],gl['meshes'][0]['primitives'][0],gl['materials'])
    for a in gl['animations']:
        tm=gl['accessors'][a['samplers'][0]['input']]
        print(a['name'],tm['count'],tm['min'],tm['max'])
export()
