"""Run from the job directory with node blender.mjs make.py"""
import sys,os
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Matrix,Quaternion,Vector
from motion import *
from publish import pack,flip
import model
from copy import deepcopy
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.context.scene.frame_start=0
bpy.context.scene.frame_end=156
# Rebuild the skeleton as in publish.skeleton, retaining the reference GLB vertex
# data, UVs, weights, normal splits, material and JPEG verbatim.
g=deepcopy(src.g)
g.pop('animations')
g['meshes']=g['meshes'][:1]
g['nodes'].pop(29)
g['nodes'][29]['children']=[28,27]
g['scenes'][0]['nodes']=[29]
g['bufferViews']=g['bufferViews'][:8]
g['accessors']=g['accessors'][:7]
buf=bytearray(src.bin[:g['bufferViews'][7]['byteOffset']+g['bufferViews'][7]['byteLength']])
pack(g,buf,'tmp/skin.glb')
bpy.ops.import_scene.gltf(filepath=os.path.abspath('tmp/skin.glb'),import_pack_images=True,bone_heuristic='BLENDER',merge_vertices=True)
ob=bpy.data.objects['body']
ob.parent=None;ob.modifiers.clear()
for o in list(bpy.data.objects):
    if o!=ob:bpy.data.objects.remove(o,do_unlink=True)
for a in list(bpy.data.armatures):bpy.data.armatures.remove(a)
arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
arm.select_set(True);ob.select_set(False)
bpy.ops.object.mode_set(mode='EDIT')
cloths=list(bones)[-4:]
for n,(p,h,d) in bones.items():
    b=arm.data.edit_bones.new(n)
    b.head=flip@h;b.tail=flip@d
    if n not in cloths:b.align_roll(Vector(flip@rest[n][1][:,1]))
    else:b.roll=0
    if p:b.parent=arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=arm
ob.modifiers.new('sw-human','ARMATURE').object=arm
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
ids={n['name']:i for i,n in enumerate(g['nodes'])}
skin=g['skins'][0]
for n in cloths:
    p,h,d=bones[n]
    i=len(g['nodes']);ids[n]=i
    g['nodes'][ids[p]].setdefault('children',[]).append(i)
    q=Matrix(R[p].T@R[n]).to_quaternion()
    g['nodes'].append(dict(name=n,rotation=[q.x,q.y,q.z,q.w],translation=list(R[p].T@flip@(h-bones[p][1]))))
    skin['joints'].append(i)
    A=np.eye(4);A[:3,:3]=C@flip@R[n];A[:3,3]=C@h
    buf.extend(np.linalg.inv(A).T.astype('<f4').tobytes())
    g['bufferViews'][7]['byteLength']+=64;g['accessors'][6]['count']+=1
def access(a,kind):
    v=np.asarray(a,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    buf.extend(v.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
g['animations']=[]
arm.animation_data_create()
for name in clips:
    a=bpy.data.actions.new(name)
    a.use_fake_user=True;arm.animation_data.action=a
    ts,fs=samples(name)
    anim=dict(name=name,channels=[],samplers=[])
    g['animations'].append(anim)
    source=access(ts/30,'SCALAR')
    def channel(n,path,values):
        # Copy the accepted start pose's float values at the two combat seams.
        key=(ids[n],path)
        ref=src.clips['ready'][1]
        if name in ('asks','goes-down') and key in ref:
            q=ref[key][0]
            if path=='rotation' and q@values[0]<0:q=-q
            values[0]=q
            if name=='asks':values[-1]=q
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
        anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    for n,(parent,_,_) in bones.items():
        pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[n]]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z))
        qprev=None;rotations=[];locations=[];scales=[]
        for t,f in zip(ts,fs):
            q=Matrix(R[n].T@flip@(f.rot(parent).T if parent else I)@f.rot(n)@flip@R[n]).to_quaternion()
            if qprev and q.dot(qprev)<0:q.negate()
            qprev=q
            pb.rotation_quaternion=q
            pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            qnode=basis@q
            rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
            if n in ('hips','skirtF') or n.startswith('fingers'):
                loc=R[n].T@flip@(f.rot(parent).T@(f.pos(n)-f.pos(parent))-(rest[n][0]-rest[parent][0]))
                pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                locations.append(list(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc)))
            if n.startswith('fingers'):
                amount=f.open[n[-1]]
                scale=mix(I[0]+I[1]+I[2],v(.38,1.64,.89),amount)
                pb.scale=scale;pb.keyframe_insert('scale',frame=float(t),group=n)
                scales.append(list(scale*np.array(node['scale'])))
        channel(n,'rotation',rotations)
        if locations:channel(n,'translation',locations)
        if scales:channel(n,'scale',scales)
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print('baked',name,len(ts),a.frame_range[:],flush=True)
    arm.animation_data.action=None
pack(g,buf,out)
arm.animation_data.action=bpy.data.actions['asks']
bpy.context.scene.frame_set(36)
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/shadow.blend'))
from audit import run
run()
# Check the shipped file independently in Blender, including the skin and clips.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath(out),bone_heuristic='BLENDER')
rig=bpy.data.objects['sw-human']
print('Reimported',len(rig.data.bones),'bones',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
assert len(rig.data.bones)==32 and len(bpy.data.actions)==5
# Contact sheet uses the host Python with Pillow and NumPy already installed.
import subprocess, shutil
if 'no-sheet' not in sys.argv:
    python=shutil.which('python3') or '/opt/homebrew/bin/python3'
    print('Compositing with',python,flush=True)
    subprocess.run([python,'sheet.py'],check=True)
# Optional game-distance perspective proofs from Blender's reimported mesh.
# The temporary camera is created only after export and reimport.
if 'proof' in sys.argv:
    scene=bpy.context.scene
    bpy.ops.object.camera_add()
    cam=bpy.context.object;scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_shadows=False;scene.display.shading.show_cavity=False
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.background_type='WORLD'
    if not scene.world:scene.world=bpy.data.worlds.new('paper')
    scene.world.color=(1,1,1)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=540;scene.render.resolution_y=680
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    cam.data.lens=57
    for n,t,az,dist,base in [('asks',36,0,4,.94),('lifts',81,130,4,.94),('goes-down',60,75,2,.53),('waits',45,0,6,.60)]:
        action=bpy.data.actions[n]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        scene.frame_set(t)
        cam.data.lens=37 if dist==2 else 57
        centre=Vector((0,-.095,base))
        cam.location=centre+Vector(flip@yaw(az)@pitch(-6)@(Y*dist))
        cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.abspath('tmp/blender-'+n+'.png')
        bpy.ops.render.render(write_still=True)
