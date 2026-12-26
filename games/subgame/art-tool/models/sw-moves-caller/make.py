"""node blender.mjs make.py
Author and sample on the reference 24-joint rig in Blender 5.1.
The binary writer keeps every non-animation accessor and bufferView intact.
Plain Python reads the final GLB again for the contact sheets and audit.
"""
import sys,os,subprocess,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here);sys.path.insert(0,str(here));sys.dont_write_bytecode=True
import bpy,numpy as np
from mathutils import Matrix,Vector,Quaternion
from math import radians
from asset import File,C,output,skin
from bake import tracks,paths,lengths

for d in ['tmp','out']:Path(d).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=max(lengths.values())
src=File()
arm=bpy.data.armatures.new('sw-caller')
rig=bpy.data.objects.new('sw-caller',arm)
sc.collection.objects.link(rig);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,p,t,axes) in C.bones.items():
    b=arm.edit_bones.new(name)
    b.head=p*.001;b.tail=t*.001
    b.align_roll(Vector(axes[:,2]))
    if parent:b.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data_create()
for n,(_,p,t,q) in C.bones.items():
    rig.pose.bones[n].rotation_mode='QUATERNION'
    assert np.max(abs(np.array(arm.bones[n].matrix_local)[:3,:3]-q))<.00001
Path('tmp/ink.jpg').write_bytes(src.view(src.g['images'][0]['bufferView']))
tex=bpy.data.images.load(str(here/'tmp/ink.jpg'))
mat=bpy.data.materials.new('India ink');
nodes=mat.node_tree.nodes;nodes.clear()
image=nodes.new('ShaderNodeTexImage');image.image=tex
em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
mat.node_tree.links.new(image.outputs[0],em.inputs[0]);mat.node_tree.links.new(em.outputs[0],out.inputs[0])
models=src.models()
def bind(m,name):
    me=bpy.data.meshes.new(name);me.from_pydata(m.p*.001,[],m.tris.tolist());me.update()
    me.uv_layers.new(name='Ink').data.foreach_set('uv',np.ascontiguousarray(m.uv/512*[1,-1]+[0,1],np.float32).ravel())
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    me.materials.append(mat)
    for j,n in enumerate(C.bones):
        group=ob.vertex_groups.new(name=n)
        for i in np.where(m.weights[:,j]>0)[0]:group.add([int(i)],float(m.weights[i,j]),'REPLACE')
    ob.modifiers.new('sw-caller','ARMATURE').object=rig
    return ob
body,stool=[bind(m,n) for m,n in zip(models,('body','stool'))]

# Bake all transforms via Blender's local pose channels. Keep quaternions on one hemisphere.
data=tracks()
def action(name,channels):
    a=bpy.data.actions.new(name);a.use_fake_user=True
    slot=a.slots.new('OBJECT',rig.name)
    bag=a.layers.new('Baked').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    N=lengths[name]+1
    for j,n in enumerate(C.bones,1):
        pb=rig.pose.bones[n]
        b=pb.bone;rest=b.matrix_local
        if b.parent:rest=b.parent.matrix_local.inverted()@rest
        delta=rest.inverted()
        marks=[[],[],[]]
        for frame in range(N):
            t,r,s=[channels[j,path][frame] for path in paths]
            r=np.roll(r,1)
            if j==1:t,r,s=[0]*3,[1,0,0,0],[1]*3
            matlocal=Matrix.LocRotScale(Vector(t),Quaternion(r),Vector(s))
            if j==1:matlocal=rest
            tr,quat,scale=(delta@matlocal).decompose()
            if frame and quat.dot(marks[1][-1])<0:quat.negate()
            for mark,k in zip(marks,[tr,quat,scale]):mark.append(k)
        for path,mark in zip(('location','rotation_quaternion','scale'),marks):
            for k,v in enumerate(np.asarray(mark).T):
                fc=bag.fcurves.new(pb.path_from_id(path),index=k)
                fc.keyframe_points.add(N)
                fc.keyframe_points.foreach_set('co',np.column_stack([np.arange(N),v]).astype(np.float32).ravel())
                for kp in fc.keyframe_points:kp.interpolation='LINEAR'
                fc.update()
    return a
actions={n:action(n,ch) for n,ch in data.items()}
File().write(data)
file=File(output)
def select(n):
    a=actions[n];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
# Check every pose against the actual modifier and original inverse bind matrices.
worst=0
for j,name in enumerate(actions):
    select(name)
    for i,mats in enumerate(file.frames(j)):
        sc.frame_set(i)
        obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts=np.empty(len(models[0].p)*3,np.float32)
        obj.data.vertices.foreach_get('co',pts)
        worst=max(worst,np.abs(pts.reshape(-1,3)*1000-skin(models[0],mats)).max())
    print('Baked',name,lengths[name]+1,'keys per channel. Peak difference (mm)',worst,flush=True)
assert worst<.05
Path('tmp/error.txt').write_text(str(worst))
# One batch of four unlit orthographic views in Cycles.
select('notice');sc.frame_set(0)
for index,angle in enumerate((0,90,180,-40)):
    for ob in [body,stool]:
        dup=ob.copy();sc.collection.objects.link(dup)
        dup.modifiers.clear()
        # Use evaluated local positions, without applying any change to the source.
        dup.data=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        dup.matrix_world=Matrix.Translation(((index-1.5)*.99,0,0))@Matrix.Rotation(radians(-angle),4,'Z')@Matrix.Translation((0,.176 if index==1 else .10,0))
body.hide_render=True;stool.hide_render=True
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Ortho'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=3.96;cam.location=(0,-6,.75);cam.rotation_euler=(radians(90),0,0)
r=sc.render;r.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;sc.cycles.filter_width=1.24
r.film_transparent=True;sc.view_settings.view_transform='Standard'
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
r.resolution_percentage=100;r.resolution_x=3168;r.resolution_y=1312;r.filepath=str(here/'tmp/turn.png')
bpy.ops.render.render(write_still=True)
# Keep all audits in an ordinary, independent Python process.
python=shutil.which('python3') or '/opt/homebrew/bin/python3'
env={k:v for k,v in os.environ.items() if not k.startswith('PYTHON')}
subprocess.run([python,'-B','finish.py'],check=True,env=env)
