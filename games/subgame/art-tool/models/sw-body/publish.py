import bpy,sys,json,os,struct
from mathutils import Matrix,Quaternion,Vector
from sample import *
sys.path.insert(0,'refs')
from inspectglb import read
flip=np.diag([-1.,-1.,1.])
def skeleton(objects):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
        for p in ob.data.polygons:p.use_smooth=True
    objects[1]['mass_kg']=1.2
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0
    bpy.context.scene.frame_end=90
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=97,export_skins=True,export_extras=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/base.blend'))
    return arm

def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def publish(arm):
    objects=load()
    g,buf=read('tmp/base.glb')
    buf=bytearray(buf)
    assert g['images'][0]['mimeType']=='image/jpeg'
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    print('skin nodes',ids)
    g['animations']=[]
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name in lengths:
        a=bpy.data.actions.new(name)
        a.use_fake_user=True
        arm.animation_data.action=a
        times=frames(name)
        if name=='run':
            times=np.unique(np.round(np.r_[times,np.arange(0,19.2,.2),19.2],6))
        if name=='roll': times=np.arange(0,21.01,.25)
        if name=='light':times=np.unique(np.r_[times,np.arange(10,15,.5)])
        if name=='heavy':times=np.unique(np.r_[times,np.arange(21,28,.5)])
        if name in ['ready','run']:
            times=np.unique(np.r_[times,.05,lengths[name]-.05])
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[evaluate(objects,name,t) for t in times]
        for n,(parent,_,_) in bones.items():
            if n=='root' or n.startswith(('grip','fingers','toe','belt','back')):continue
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            def joint(p):
                return Matrix(R[n].T@flip@p.rot(parent).T@p.rot(n)@flip@R[n]).to_quaternion()
            for index,(t,p) in enumerate(zip(times,poses)):
                q=joint(p)
                # identical incoming and outgoing angular velocities at the repeating seam
                seam=name in ('run','ready') and index in (1,len(times)-2)
                if seam:
                    q0=joint(poses[0])
                    right=q0.rotation_difference(joint(poses[1]))
                    left=joint(poses[-2]).rotation_difference(q0)
                    tangent=right.slerp(left,.5)
                    q=q0@(tangent if index==1 else tangent.inverted())
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qnode=basis@q
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if n=='hips':
                    loc=R[n].T@flip@(p.pos(n)-rest[n][0])
                    if seam:
                        v0=poses[0].pos(n)
                        delta=(poses[1].pos(n)-poses[-2].pos(n))*.5
                        loc=R[n].T@flip@(v0-rest[n][0]+delta*(1 if index==1 else -1))
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:])
        arm.animation_data.action=None
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,'out/sw-body.glb')
