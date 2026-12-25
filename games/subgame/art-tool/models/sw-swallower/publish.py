"""Blender bind skeleton and glTF animation bake.

The IK is evaluated by moves at the sample times, so the runtime has only
ordinary keyed local TRS tracks. No controls or constraints leak into the GLB.
"""
import json,struct,os
import bpy
from mathutils import Matrix,Quaternion,Vector
from moves import *

def skeleton(objects):
    arm=bpy.data.objects.new('sw-glutton',bpy.data.armatures.new('sw-glutton'))
    bpy.context.collection.objects.link(arm)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones.new(n)
        j.head=a;j.tail=b
        j.align_roll(Vector(Y if abs(unit(b-a)@Y)<.9 else Z))
        if p:j.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for obj in objects:
        obj.parent=arm
        obj.modifiers.new('sw-glutton','ARMATURE').object=arm
        obj.select_set(True)
    s=bpy.context.scene
    s.render.fps=30;s.frame_start=0;s.frame_end=120
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,
        export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_extras=False,
        export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,
        export_rest_position_armature=True,export_apply=False,export_vertex_color='NONE',use_selection=True)
    return arm

def read(path):
    raw=open(path,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])

def write(path,g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def publish(obs):
    arm=skeleton(obs)
    g,buf=read('tmp/bind.glb')
    ids={o['name']:i for i,o in enumerate(g['nodes'])}
    print('nodes',list(ids))
    g['animations']=[]
    # Standard viewers can also show the painted lighting.
    mat=g['materials'][0]
    mat['doubleSided']=False
    mat['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=['KHR_materials_unlit']
    rotations={n:np.array(j.matrix_local.to_3x3()) for n,j in arm.data.bones.items()}

    def access(array,kind):
        data=np.asarray(array,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes))
        buf.extend(data.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(data),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(data.min())],max=[float(data.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1

    arm.animation_data_create()
    for name,last in clips.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        frames=np.arange(last+1)
        poses=[sample(name,t) for t in frames]
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        times=access(frames/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=times,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))

        for n,(p,a,b) in bones.items():
            if p is None:continue
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            prior=None
            rot=[];locations=[];scales=[]
            R=rotations[n]
            for i,f in enumerate(poses):
                q=Matrix(R.T@f.r[p].T@f.r[n]@R).to_quaternion()
                if prior and prior.dot(q)<0:q.negate()
                prior=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=i,group=n)
                qg=basis@q
                rot.append([qg.x,qg.y,qg.z,qg.w])
                if n=='hips':
                    loc=R.T@(f.pos[n]-a)
                    pb.location=loc;pb.keyframe_insert('location',frame=i,group=n)
                    locations.append(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
                if n.startswith('belly'):
                    val=f.scale[n]/f.scale[p]
                    pb.scale=(val,)*3;pb.keyframe_insert('scale',frame=i,group=n)
                    scales.append([val]*3)
            channel(n,'rotation',rot)
            if locations:channel(n,'translation',locations)
            if scales:channel(n,'scale',scales)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('actions',name,action.frame_range[:])
        arm.animation_data.action=None
        for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    write('out/sw-swallower.glb',g,buf)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/keeper.blend'),compress=True)
