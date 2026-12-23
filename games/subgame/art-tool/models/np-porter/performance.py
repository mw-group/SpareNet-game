# 19 deform bones. All pose calculations below use the model space rest
# transforms. Convert the resulting rotations to local Blender channels once.
arm=bpy.data.armatures.new('Porter')
rig=bpy.data.objects.new('Porter',arm)
scene.collection.objects.link(rig)
active(rig)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    p=arm.edit_bones.new(name)
    p.head=xyz(a);p.tail=xyz(b)
    if parent:p.parent=arm.edit_bones[parent]
bone('hips',(0,3,517),(0,0,421))
bone('spine',(0,0,421),(0,3,339),'hips')
bone('chest',(0,3,339),(0,-4,219),'spine')
bone('neck',(0,-4,219),(0,-18,151),'chest')
bone('head',(0,-18,151),(0,-21,37),'neck')
for s in (1,-1):
    e=suffix(s)
    bone('shoulder'+e,(s*25,0,241),(s*119,1,254),'chest')
    bone('upper_arm'+e,(s*119,1,254),(s*145,6,393),'shoulder'+e)
    bone('forearm'+e,(s*145,6,393),(s*165,-34,544),'upper_arm'+e)
    bone('hand'+e,(s*165,-34,544),(s*157,-54,631),'forearm'+e)
    bone('thigh'+e,(s*57,3,517),(s*58,-10,743),'hips')
    bone('shin'+e,(s*58,-10,743),(s*60,0,957),'thigh'+e)
    bone('foot'+e,(s*60,0,957),(s*74,-106,992),'shin'+e)
bpy.ops.object.mode_set(mode='OBJECT')
body.parent=rig
mod=body.modifiers.new('Livery','ARMATURE');mod.object=rig
for b in arm.bones:body.vertex_groups.new(name=b.name)
for j,w in enumerate(W):
    for name,f in w.items():body.vertex_groups[name].add([j],f,'REPLACE')
rests={b.name:b.head_local.copy() for b in arm.bones}
axes={b.name:b.matrix_local.to_3x3() for b in arm.bones}
def rot(x=0,y=0,z=0):
    return Euler(tuple(map(radians,(x,y,z))),'XYZ').to_matrix()
def blend(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)
def ease(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*x*(10+x*(-15+6*x))
lengths={'stand':120,'walk':40,'turn':90,'bow':75}
sole=[xyz(p) for p in V if p[2]>990 and p[0]>0]
def step(k):
    # In world space the floor contact point keeps exactly the same y for
    # 20 frames, then travels one complete stride as the foot clears the floor.
    t=max(0,(k-20)/20)
    y=(k-10)*.8/30-40*.8/30*t*t*(3-2*t)
    pitch=21*blend(k,16,24)-26*blend(k,24,36)+5*blend(k,36,40)
    tilt=rot(pitch)
    a=radians(pitch)
    contact=min(sole,key=lambda p:p[1]*sin(a)+p[2]*cos(a))
    floor=-(contact[1]*sin(a)+contact[2]*cos(a))
    y+=contact[1]*(1-cos(a))+contact[2]*sin(a)
    return tilt,Vector((0,y,floor+.041*sin(pi*t)**2))
def legIK(s,hip,target,tilt,R):
    e=suffix(s)
    a,b,c='thigh'+e,'shin'+e,'foot'+e
    h,k,l=rests[a],rests[b],rests[c]
    A=(k-h).length;B=(l-k).length
    ray=target-hip;d=ray.length
    assert d<A+B+.00001, (s,d,A+B)
    ray.normalize()
    fwd=Vector((0,-1,0))
    off=(fwd-ray*ray.dot(fwd)).normalized()
    down=(A*A+d*d-B*B)/(2*d)
    knee=hip+ray*down+off*sqrt(max(0,A*A-down*down))
    R[a]=(k-h).rotation_difference(knee-hip).to_matrix()
    R[b]=(l-k).rotation_difference(target-knee).to_matrix()
    R[c]=tilt
def pose(name,frame):
    t=frame/lengths[name];u=2*pi*t
    R={b.name:rot() for b in arm.bones}
    offset=Vector((0,0,0))
    if name=='walk':
        stride=cos(u)
        R['hips']=rot(0,.92*sin(u),-4*stride)
        R['spine']=rot(1.2,-.55*sin(u),.5*stride)
        R['chest']=rot(1.65+.47*sin(2*u),-1.38*sin(u),3*stride)
        R['neck']=rot(1.45-.24*sin(2*u),-.84*sin(u),1.85*stride)
        R['head']=rot(.8+.45*cos(2*u),-.56*sin(u-.3),1.2*cos(u-.28))
        offset.x=.016*sin(u-.1)
        offset.z=-.031-.019*cos(2*u-.36)
        targets={}
        for s in (1,-1):
            e=suffix(s);k=(frame+(0 if s==1 else 20))%40
            tilt,D=step(k)
            target=tilt@rests['foot'+e]+D
            hip=rests['hips']+R['hips']@(rests['thigh'+e]-rests['hips'])
            targets[s]=hip,target,tilt
            A=(rests['shin'+e]-rests['thigh'+e]).length
            B=(rests['foot'+e]-rests['shin'+e]).length
            dist=hip+offset-target
            bound=sqrt((A+B-.002)**2-dist.x**2-dist.y**2)+target.z-hip.z
            offset.z=min(offset.z,bound)
        for s in (1,-1):
            hip,target,tilt=targets[s]
            legIK(s,hip+offset,target,tilt,R)
            e=suffix(s)
            a=cos(u-.19)*s
            R['shoulder'+e]=rot(2*a,-s*.65,4*stride)
            R['upper_arm'+e]=rot(9.2*a+.95,-s*1.1,1.9*stride)
            R['forearm'+e]=rot(10.5*a-1.65,-s*1.7,1*stride)
            R['hand'+e]=rot(9*s*cos(u-.44)-1.45,-s*1.8,1.3*stride)
    else:
        breath=.5-.5*cos(u)
        if name=='turn':breath*=.42
        if name=='bow':breath=0
        bow=ease(t,.035,.455)-ease(t,.551,.969) if name=='bow' else 0
        nod=ease(t,0,.401)-ease(t,.582,.995) if name=='bow' else 0
        turn=ease(t,.047,.927) if name=='turn' else 0
        R['spine']=rot(11*bow-.69*breath)
        R['chest']=rot(22*bow-1.09*breath)
        R['neck']=rot(24*bow-.35*breath,0,-17*turn)
        R['head']=rot(24*bow+7*nod-.18*sin(u)*breath-2.0*turn,0,-70*turn)@rot(0,5.6*turn)
        for s in (1,-1):
            e=suffix(s)
            R['shoulder'+e]=rot(18*bow-.62*breath,-s*(1.04*breath+.34*bow))
            R['upper_arm'+e]=rot(6*bow-.2*breath,-s*(.58*breath+.6*bow))
            R['forearm'+e]=rot(3*bow+.35*breath,-s*(.47*breath+.73*bow))
            R['hand'+e]=rot(6*bow,-s*.58*breath)
    return offset,R
actions={}
rig.animation_data_create()
for name,n in lengths.items():
    action=bpy.data.actions.new(name)
    rig.animation_data.action=action
    for frame in range(n+1):
        delta,R=pose(name,frame)
        for p in rig.pose.bones:
            b=p.name; ax=axes[b]
            d=R[b] if not p.parent else R[p.parent.name].transposed()@R[b]
            p.rotation_mode='QUATERNION'
            p.rotation_quaternion=(ax.transposed()@d@ax).to_quaternion()
            p.keyframe_insert(data_path="rotation_quaternion",frame=frame,group=b)
        root=rig.pose.bones['hips']
        root.location=axes['hips'].transposed()@delta
        root.keyframe_insert(data_path='location',frame=frame,group='hips')
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for point in fc.keyframe_points:point.interpolation='LINEAR'
    actions[name]=action
    rig.animation_data.action=None
def perform(name,frame):
    rig.animation_data.action=actions[name]
    scene.frame_set(int(frame),subframe=frame%1)
def capture(name,frame):
    perform(name,frame)
    return bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
scene.frame_start=0;scene.frame_end=120
perform('stand',0)
active(rig);body.select_set(True)
if 'draft' not in args:
    bpy.ops.export_scene.gltf(filepath=str(base/'out/np-porter.glb'),export_format='GLB',
        export_yup=True,export_texcoords=True,export_normals=True,export_tangents=False,
        export_image_format='AUTO',export_jpeg_quality=96,export_materials='EXPORT',export_skins=True,
        export_cameras=False,export_lights=False,export_morph=False,export_animations=True,
        export_frame_range=False,export_frame_step=1,export_force_sampling=True,
        export_animation_mode='ACTIONS',export_optimize_animation_size=False,
        export_anim_single_armature=True,export_leaf_bone=False,export_all_influences=False,
        export_draco_mesh_compression_enable=False)
