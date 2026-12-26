"""Author the Blender skeleton and actions. Keep subframe key times and
quaternion signs through glTF export, including the partial 19th walk frame."""
import os,json,struct,bpy
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from motion import bones,moves,lengths,seat_load
def read_glb(path):
    with open(path,'rb') as f:
        header=f.read(12);n,typ=struct.unpack('<I4s',f.read(8))
        g=json.loads(f.read(n));n,typ=struct.unpack('<I4s',f.read(8))
        return g,bytearray(f.read(n))
def write_glb(g,b,path):
    b.extend(bytes(-len(b)%4))
    g['buffers'][0]['byteLength']=len(b)
    h=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    h+=b' '*(-len(h)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(h)+len(b)+28,len(h),b'JSON'))
        f.write(h);f.write(struct.pack('<I4s',len(b),b'BIN\0'));f.write(b)
def skeleton(objects,img):
    mat=bpy.data.materials.new('Lampblack')
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    shader=nodes.get('Principled BSDF')
    mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Metallic'].default_value=0.
    rig=bpy.data.objects.new('sw-rummager',bpy.data.armatures.new('sw-rummager'))
    bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for k,(parent,a,b) in bones.items():
        bone=rig.data.edit_bones.new(k);bone.head=a;bone.tail=b
        bone.align_roll(Vector((0,0,1) if k in ('root','head','neck') or k.startswith('foot') else (0,-1,0)))
        if parent:bone.parent=rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.data.materials.append(mat);ob.parent=rig
        ob.modifiers.new('Rummager','ARMATURE').object=rig
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/rest.glb'),export_format='GLB',export_animations=False,
        export_yup=True,export_image_format='JPEG',export_jpeg_quality=99,export_skins=True,
        export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,
        export_rest_position_armature=True,export_cameras=False,export_lights=False,export_draco_mesh_compression_enable=False)
    return rig
def times(name):
    T=lengths[name]
    h={'idle':1,'rummage':.5,'walk':.2}[name]
    k=np.r_[np.arange(0,T-.00001,h),T,.05,T-.05]
    if name=='walk':k=np.r_[k,2.4,6.98,11.7,16.28,np.arange(0,19)]
    if name=='rummage':k=np.r_[k,np.arange(34,48,.25)]
    return np.unique(k.round(6))
def publish(objects,img,skins):
    arm=skeleton(objects,img)
    g,b=read_glb('tmp/rest.glb')
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert len(g['materials'])==1
    mat=g['materials'][0]
    mat['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=sorted(set(g.get('extensionsUsed',[]))|{'KHR_materials_unlit'})
    mat['doubleSided']=False
    ids={ob['name']:j for j,ob in enumerate(g['nodes'])}
    print('GLB nodes',ids)
    def accessor(data,kind):
        a=np.asarray(data,dtype='<f4')
        b.extend(bytes(-len(b)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
        b.extend(a.tobytes())
        info=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':info.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(info)
        return len(g['accessors'])-1
    g['animations']=[]
    arm.animation_data_create()
    rest={k:np.array(j.matrix_local.to_3x3()) for k,j in arm.data.bones.items()}
    for name,move in moves.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        t=times(name);states=[seat_load(move(float(f)),skins) for f in t]
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        axis=accessor(t/30,'SCALAR')
        def channel(k,target,data):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=target)))
            anim['samplers'].append(dict(input=axis,output=accessor(data,'VEC4' if target=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for k,(par,base,_) in bones.items():
            bone=arm.pose.bones[k];bone.rotation_mode='QUATERNION'
            node=g['nodes'][ids[k]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            def local(p):
                if not par:return Quaternion()
                return Matrix(rest[k].T@p.R[par].T@p.R[k]@rest[k]).to_quaternion().normalized()
            qs=[local(p) for p in states]
            # Equal angular velocity on either side of the seam, including stationary channels.
            qs[-1]=qs[0].copy()
            d=qs[0].rotation_difference(qs[1]).slerp(qs[-2].rotation_difference(qs[0]),.5)
            qs[1]=qs[0]@d;qs[-2]=qs[0]@d.inverted()
            qs_gl=[];loc_gl=[]
            for j,(frame,p,q) in enumerate(zip(t,states,qs)):
                if j and q.dot(qs[j-1])<0:q.negate()
                bone.rotation_quaternion=q
                bone.keyframe_insert('rotation_quaternion',frame=float(frame),group=k)
                world=(basis@q).normalized()
                qs_gl.append([world.x,world.y,world.z,world.w])
                if k in ('hips','bundle1'):
                    def offset(p):
                        return p.R[par].T@(p.H[k]-p.H[par])-(base-bones[par][1])
                    h=offset(p)
                    if j==1 or j==len(t)-2:h=offset(states[0])+(offset(states[1])-offset(states[-2]))*(.5 if j==1 else -.5)
                    loc=rest[k].T@h
                    bone.location=loc;bone.keyframe_insert('location',frame=float(frame),group=k)
                    loc_gl.append(list(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc)))
            channel(k,'rotation',qs_gl)
            if loc_gl:channel(k,'translation',loc_gl)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for point in fc.keyframe_points:point.interpolation='LINEAR'
        print('baked',name,action.frame_range[:],len(t))
        arm.animation_data.action=None
    bpy.context.scene.frame_set(0)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    img.pack()
    prefs=bpy.context.preferences.filepaths
    if hasattr(prefs,"file_preview_type"):prefs.file_preview_type="NONE"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/rummager.blend'))
    write_glb(g,b,'out/sw-rummager.glb')
    return g,b
