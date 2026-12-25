"""Blender skin export plus root-stationary glTF channels sampled from the IK rig.
Store actions in the working blend as well. No control objects in the runtime file."""
import os,json,struct
from mathutils import Matrix,Quaternion,Vector
import bpy
from moves import *
import sheet
from inspectpose import apply
from sculpt import data
def read(path):
    raw=open(path,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(buf)+28,len(j),b'JSON'))
        fp.write(j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def skeleton(objects):
    bpy.ops.object.select_all(action='DESELECT')
    name='sw-carrier'
    arm=bpy.data.objects.new(name,bpy.data.armatures.new(name))
    bpy.context.collection.objects.link(arm);arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,p,q) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=p;b.tail=q
        b.align_roll(Vector(Y if abs(unit(q-p)@Y)<.9 else Z))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new(name,'ARMATURE').object=arm

    scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=90;scene.render.fps=30
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/rest.glb'),export_format='GLB',
        export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,
        export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,
        export_rest_position_armature=True,export_all_influences=False,export_morph=False)
    return arm

def write(arm):
    g,buf=read('tmp/rest.glb')
    ids={g['nodes'][k]['name']:k for k in g['skins'][0]['joints']}
    print('joints',ids)
    assert set(ids)==set(bones)
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['animations']=[]
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g['materials'][0]['doubleSided']=False
    def accessor(values,kind):
        a=np.array(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        meta=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':meta.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(meta)
        return len(g['accessors'])-1
    arm.animation_data_create()
    for name,clip in [('idle',idle),('walk',walk)]:
        frames=np.arange(lengths[name]+1,dtype=float)
        if name=='walk':frames=np.sort(np.append(frames,22.5))
        poses=[clip(t) for t in frames]
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        times=accessor(frames/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        def channel(n,path,samples):
            dest=accessor(samples,'VEC4' if path=='rotation' else 'VEC3')
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=times,output=dest,interpolation='LINEAR'))
        for n,(parent,p,q) in bones.items():
            if not parent:continue
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            basis=np.array(pb.bone.matrix_local.to_3x3())
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',(0,0,0,1))
            bind=Quaternion((w,x,y,z));offset=Vector(node.get('translation',(0,0,0)))
            rotations=[];positions=[];prev=None
            for t,pose in zip(frames,poses):
                rot=Matrix(basis.T@pose.rot(parent).T@pose.rot(n)@basis).to_quaternion()
                if prev is not None and prev.dot(rot)<0:rot.negate()
                prev=rot
                pb.rotation_quaternion=rot;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                out=bind@rot
                rotations.append((out.x,out.y,out.z,out.w))
                if n=='hips':
                    loc=Vector(basis.T@(pose.pos(n)-p))
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                    positions.append(offset+bind@loc)
            channel(n,'rotation',rotations)
            if positions:channel(n,'translation',positions)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:key.interpolation='LINEAR'
        arm.animation_data.action=None
        print('action',name,action.frame_range[:])
    bpy.context.scene.frame_set(0)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    pack(g,buf,'out/sw-leadback.glb')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/carrier.blend'))

def run(objects,args):
    if 'paint' in args:return sheet.proof(objects)
    if 'draft' not in args:
        write(skeleton(objects))
        import verify
        verify.check()
    if 'export' not in args:sheet.sheet(objects)
