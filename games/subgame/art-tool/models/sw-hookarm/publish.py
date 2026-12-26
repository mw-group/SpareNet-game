"""Write a Blender file with baked actions, then transfer the very same
local channels to GLB. Keeps constant tracks and the two fractional end
samples that would be lost by the default action optimizer."""
import os,json,struct
import bpy
from mathutils import Matrix,Vector,Quaternion
from moves import *
def skeleton(obs):
    arm=bpy.data.objects.new('sw-weigher',bpy.data.armatures.new('sw-weigher'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,a,b) in bones.items():
        j=arm.data.edit_bones.new(name)
        j.head=a*.001;j.tail=b*.001
        j.align_roll(Vector(Z if abs(unit(b-a)@Z)<.93 else F))
        if parent:j.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in obs:
        o.modifiers.new('sw-weigher','ARMATURE').object=arm
        o.parent=arm
    bpy.context.view_layer.update()
    return arm
def read(path):
    data=open(path,'rb').read()
    offset=20+struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:offset]),bytearray(data[offset+8:])
def write(path,g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON'))
        fp.write(j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def times_for(name):
    end=lengths[name]
    return np.r_[0,.075,np.arange(.5,end,.5) if name=='walk' else np.arange(1,end),end-.075,end]
def publish(obs):
    arm=skeleton(obs)
    path=os.path.abspath('tmp/rest.glb')
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_animations=False,export_skins=True,
          export_image_format='JPEG',export_jpeg_quality=98,export_attributes=False,export_normals=True,export_texcoords=True,
          export_all_influences=False,export_rest_position_armature=True)
    g,buf=read(path)
    print('material',g['materials'],'joints',len(g['skins'][0]['joints']))
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==len(bones)
    nodes={n['name']:i for i,n in enumerate(g['nodes'])}
    g['animations']=[]
    bind={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        block=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,type=kind,count=len(v))
        if kind=='SCALAR':block.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(block)
        return len(g['accessors'])-1
    arm.animation_data_create()
    for name,fn in [('idle',idle),('walk',walk)]:
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        anim=dict(name=name,samplers=[],channels=[])
        g['animations'].append(anim)
        times=times_for(name)
        poses=[fn(t) for t in times]
        src=access(times/30,'SCALAR')
        def channel(n,path,values):
            dst=access(values,'VEC4' if path=='rotation' else 'VEC3')
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=nodes[n],path=path)))
            anim['samplers'].append(dict(input=src,output=dst,interpolation='LINEAR'))
        for n,(parent,a0,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][nodes[n]]
            x,y,z,w=node.get('rotation',(0,0,0,1));basis=Quaternion((w,x,y,z))
            def joint(p):
                if parent is None:return Quaternion((1,0,0,0))
                return Matrix(bind[n].T@p.r[parent].T@p.r[n]@bind[n]).to_quaternion()
            rots=list(map(joint,poses))
            locs=[]
            if n in ('hips','shoulderR','hook'):
                # Local translations support scapula travel and casts in later clips.
                for p in poses:
                    shift=p.r[parent].T@(p.p[n]-p.p[parent])-(a0-start(parent))
                    locs.append(Vector(bind[n].T@shift*.001))
                if max(q.length for q in locs)<1e-7:locs=[]
            scales=[(1,p.scale,1) for p in poses] if n=='cord' and any(p.scale!=1 for p in poses) else []
            # Equal angular and linear velocities on the two sides of the seam
            tangent=rots[0].rotation_difference(rots[1]).slerp(rots[-2].rotation_difference(rots[0]),.5)
            rots[1]=rots[0]@tangent;rots[-2]=rots[0]@tangent.inverted()
            if locs:
                tangent=(locs[1]-locs[-2])*.5
                locs[1]=locs[0]+tangent;locs[-2]=locs[0]-tangent
            rotations=[];locations=[]
            for i,(q,t) in enumerate(zip(rots,times)):
                if i and q.dot(rots[i-1])<0:q.negate()
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                quat=(basis@q).normalized()
                rotations.append([quat.x,quat.y,quat.z,quat.w])
                if scales:
                    pb.scale=scales[i]
                    pb.keyframe_insert('scale',frame=float(t),group=n)
                if locs:
                    pb.location=locs[i]
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(Vector(node.get('translation',(0,0,0)))+basis@locs[i])
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
            if scales:channel(n,'scale',scales)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('baked',a.name,a.frame_range[:])
        arm.animation_data.action=None
    for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/sw-weigher.blend'))
    write('out/sw-hookarm.glb',g,buf)
    arm.hide_render=True
    return arm
