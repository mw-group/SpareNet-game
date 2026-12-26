"""Blender skeleton and a linear, identically sampled GLB and Blender action bake."""
import bpy,os,json,struct
from mathutils import Matrix,Quaternion,Vector
from control import *

def read(path):
    raw=open(path,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def pack(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-catcher.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON'))
        f.write(s);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
def skeleton(body):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-catcher',bpy.data.armatures.new('sw-catcher'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,h,t) in B.items():
        bone=arm.data.edit_bones.new(n);bone.head=h;bone.tail=t
        bone.align_roll(Vector(Z if abs(unit(t-h)[2])<.85 else -Y))
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    body.parent=arm;body.modifiers.new('sw-catcher','ARMATURE').object=arm;body.select_set(True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/rest.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False,export_yup=True,export_skins=True,export_extras=False,export_attributes=False,export_texcoords=True,export_normals=True,export_all_influences=False,export_image_format='JPEG',export_jpeg_quality=98,export_rest_position_armature=True)
    return arm
def bake(body):
    arm=skeleton(body)
    g,buf=read('tmp/rest.glb')
    assert g['images'][0]['mimeType']=='image/jpeg'
    g['extensionsUsed']=list(dict.fromkeys(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
    mat=g['materials'][0];mat['extensions']={'KHR_materials_unlit':{}}
    mat['pbrMetallicRoughness']={'baseColorTexture':mat['pbrMetallicRoughness']['baseColorTexture']}
    mat['doubleSided']=False
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    print('nodes',ids)
    g['animations']=[]
    def add(arr,kind):
        v=np.array(arr,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(v),type=kind)
        if kind=='SCALAR':a.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,(control,duration) in motions.items():
        act=bpy.data.actions.new(name);act.use_fake_user=True
        arm.animation_data.action=act
        times=np.unique(np.r_[np.arange(duration+1),.05,duration-.05])
        poses=[control(t) for t in times]
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        frames=add(times/30,'SCALAR')
        def channel(n,prop,data):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=prop)))
            anim['samplers'].append(dict(input=frames,output=add(data,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,tail) in B.items():
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',(0,0,0,1))
            basis=Quaternion((w,x,y,z))
            bone=arm.pose.bones[n];bone.rotation_mode='QUATERNION'
            rot=[];loc=[]
            for p in poses:
                q=Matrix(R[n].T@p.r.get(parent,I).T@p.r[n]@R[n]).to_quaternion()
                if rot and q.dot(rot[-1])<0:q.negate()
                rot.append(q)
                if n=='hips':loc.append(Vector(R[n].T@(p.p[n]-head)))
            # Share the tangent across the join on both sides of each loop.
            tangent=rot[0].rotation_difference(rot[1]).slerp(rot[-2].rotation_difference(rot[-1]),.5)
            rot[1]=rot[0]@tangent;rot[-2]=rot[-1]@tangent.inverted()
            if loc:
                v=(loc[1]-loc[-2])*.5;loc[1]=loc[0]+v;loc[-2]=loc[-1]-v
            qr=[];qt=[]
            for i,t in enumerate(times):
                bone.rotation_quaternion=rot[i]
                bone.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                q=basis@rot[i]
                qr.append((q.x,q.y,q.z,q.w))
                if loc:
                    bone.location=loc[i];bone.keyframe_insert('location',frame=float(t),group=n)
                    qt.append(tuple(Vector(node['translation'])+basis@loc[i]))
            channel(n,'rotation',qr)
            if loc:channel(n,'translation',qt)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('action',name,act.frame_range[:])
        arm.animation_data.action=None
    pack(g,buf)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/catcher.blend'))
