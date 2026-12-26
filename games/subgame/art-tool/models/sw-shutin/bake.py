"""Export Blender's meshes, joints and inverse binds, then store the baked
linear samplers directly so subframe times and stationary channels survive."""
from control import *
import bpy,struct,json
from mathutils import Vector,Quaternion,Matrix
def readglb(file):
    b=open(file,'rb').read()
    j=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+j]),bytearray(b[28+j:])
def writeglb(g,buf,file):
    g['buffers'][0]['byteLength']=len(buf)
    a=json.dumps(g,separators=(',',':')).encode()
    a+=b' '*(-len(a)%4)
    buf.extend(b'\0'*(-len(buf)%4))
    with open(file,'wb') as stream:
        stream.write(struct.pack('<4sIII4s',b'glTF',2,28+len(a)+len(buf),len(a),b'JSON')+a+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(obs):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-shutin',bpy.data.armatures.new('sw-shutin'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,p,q) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=p;b.tail=q
        b.align_roll(Vector(rest[n][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs:
        ob.parent=arm
        ob.modifiers.new('sw-shutin','ARMATURE').object=arm
    sc=bpy.context.scene;sc.frame_start=0;sc.frame_end=150
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=readglb('tmp/bind.glb')
    ids={n['name']:i for i,n in enumerate(g['nodes']) if 'mesh' not in n}
    assert set(bones)<=set(ids)
    g['animations']=[]
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    def access(values,kind):
        a=np.asarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        desc=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':desc.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(desc)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,length in lengths.items():
        times=np.unique(np.r_[np.arange(0,length+.01,1 if name!='walk' else .5),.08,length-.08])
        act=bpy.data.actions.new(name);act.use_fake_user=True
        arm.animation_data.action=act
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        src=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=src,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[motion(name,t) for t in times]
        for n,(parent,head,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z));base=Vector(node.get('translation',(0,0,0)))
            locs=[];rots=[];scales=[]
            for f in poses:
                origin,mat=f.d[parent] if parent else (O,I)
                at,T=f.d[n]
                local=np.linalg.inv(mat)
                L=R[n].T@(local@(at-origin)-(head-(rest[parent][0] if parent else O)))
                A=R[n].T@local@T@R[n]
                scl=np.linalg.norm(T[:,0])/np.linalg.norm(mat[:,0]);q=Matrix(A/scl).to_quaternion()
                if rots and q.dot(rots[-1])<0:q.negate()
                rots.append(q);locs.append(L);scales.append(scl)
            delta=(locs[1]-locs[-2])*.5
            locs[1]=locs[0]+delta;locs[-2]=locs[0]-delta
            right=rots[0].rotation_difference(rots[1]);left=rots[-2].rotation_difference(rots[0])
            delta=right.slerp(left,.5)
            rots[1]=rots[0]@delta;rots[-2]=rots[0]@delta.inverted()
            move=n in ('root','hips','case','legL','legR')
            resize=n in ('legL','legR')
            samples=[]
            for t,loc,q,s in zip(times,locs,rots,scales):
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qc=(basis@q).normalized()
                samples.append([qc.x,qc.y,qc.z,qc.w])
                if move:
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                if resize:
                    pb.scale=(s,)*3;pb.keyframe_insert('scale',frame=float(t),group=n)
            channel(n,'rotation',samples)
            if move:channel(n,'translation',[base+basis@Vector(l) for l in locs])
            if resize:channel(n,'scale',[[s]*3 for s in scales])
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,act.frame_range[:])
        arm.animation_data.action=None
        for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    writeglb(g,buf,'out/sw-shutin.glb')
    sc.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/rig.blend'))
