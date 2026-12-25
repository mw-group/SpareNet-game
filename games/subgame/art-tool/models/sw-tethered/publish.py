"""Blender skeleton, 30 fps action bake and lossless GLB animation channels."""
import bpy,os,json,struct
from mathutils import Matrix,Quaternion,Vector
from moves import *
flip=np.diag([1.,-1.,1.])
def make_rig(ms,bind):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-kite',bpy.data.armatures.new('sw-kite'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n)
        a=bind.pos(n);p=bind.point(n,tail)
        if n.startswith('cord'):p=bind.path[int(n[-1])]
        b.head=flip@a;b.tail=flip@p
        b.align_roll(Vector(flip@(X if abs(unit(p-a)[0])<.91 else Z)))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for m in ms:
        m.ob.parent=arm
        m.ob.modifiers.new('sw-kite','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def read(path):
    b=open(path,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),bytearray(b[n+28:])
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def palette(f,bind):
    delta={n:f.mat(n)@bind.mat(n).T for n in bones}
    return np.stack([np.column_stack((delta[n],f.pos(n)-delta[n]@bind.pos(n))) for n in bones])
def deformed(m,f,bind):
    return np.einsum('ijk,ik->ij',(m.weights@palette(f,bind).reshape(-1,12)).reshape(-1,3,4),m.homogeneous)
def prep(ms,bind):
    for m in ms:
        m.weights=np.array([[w.get(n,0.) for n in bones] for w in m.W])
        m.homogeneous=np.c_[bind.skin(m),np.ones(len(m.P))]
def publish(ms,bind):
    arm=make_rig(ms,bind)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=read('tmp/bind.glb')
    assert g['images'][0]['mimeType']=='image/jpeg' and len(g['images'])==1
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    g['materials'][0]['doubleSided']=False
    ids={n['name']:i for i,n in enumerate(g['nodes']) if i in g['skins'][0]['joints']}
    assert all(n in ids for n in bones)
    print('skin',list(ids))
    def stream(a,t):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=t,count=len(v),componentType=5126)
        if t=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    g['animations']=[]
    R={b.name:flip@np.array(b.matrix_local.to_3x3()) for b in arm.data.bones}
    arm.animation_data_create()
    for name,end in lengths.items():
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        times=np.r_[0.,.1,np.arange(1,end),end-.1,end]
        frames=[motion(name,t,ms[1].P[:ms[1].rock]) for t in times]
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim);source=stream(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=stream(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            base=Quaternion((w,x,y,z));tr=Vector(node.get('translation',(0,0,0)))
            qprev=None;rotations=[];locations=[]
            def evaluate(f):
                pr=f.mat(parent)@bind.mat(parent).T if parent else I
                a=f.pos(parent) if parent else O
                b=bind.pos(parent) if parent else O
                t=R[n].T@(pr.T@(f.pos(n)-a)-(bind.pos(n)-b))
                r=Matrix(R[n].T@pr.T@f.mat(n)@bind.mat(n).T@R[n]).to_quaternion()
                return r,t
            # Match one-sided derivatives of the linearly interpolated loop.
            r0,p0=evaluate(frames[0]);left,pl=evaluate(frames[-2]);right,pr=evaluate(frames[1])
            delta=left.rotation_difference(r0).slerp(r0.rotation_difference(right),.5)
            for j,(t,f) in enumerate(zip(times,frames)):
                q,p=evaluate(f)
                if j in [1,len(times)-2]:
                    sign=1 if j==1 else -1
                    q=r0@(delta if sign>0 else delta.inverted())
                    p=p0+sign*(pr-pl)*.5
                if qprev is not None and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qr=base@q
                rotations.append([qr.x,qr.y,qr.z,qr.w])
                if n in ['hips','stone'] or n.startswith('cord'):
                    pb.location=p
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(tr+base@Vector(p))
                else:assert length(p)<1e-6,(n,p)
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:],len(times))
        arm.animation_data.action=None
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/kite.blend'))
    pack(g,buf,'out/sw-tethered.glb')
