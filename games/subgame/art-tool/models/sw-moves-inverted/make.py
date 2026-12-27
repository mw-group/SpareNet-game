"""Build with node blender.mjs make.py
After Blender returns, python3 review.py draw and python3 publish.py
read the actual output, including the linear interpolation between samples.
"""
import os,sys
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Matrix,Vector
from glb import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0
scene.frame_end=108
bpy.context.preferences.filepaths.save_version=0
g,b=read(src)
g.pop('animations')
g['accessors']=g['accessors'][:7]
b=b[:g['bufferViews'][8]['byteOffset']]
g['bufferViews']=g['bufferViews'][:8]
put('tmp/neutral.glb',g,b)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('tmp/neutral.glb'),bone_heuristic='BLENDER')
arm=next(o for o in scene.objects if o.type=='ARMATURE')
assert set(arm.pose.bones.keys())==set(parents)
arm.animation_data_create()
def bake(clip,ts,curves,R,g):
    act=bpy.data.actions.new(clip)
    act.use_fake_user=True
    arm.animation_data.action=act
    for n,p in parents.items():
        pb=arm.pose.bones[n]
        pb.rotation_mode='QUATERNION'
        Q=curves[n,'rotation']
        loc=curves.get((n,'translation'))
        # The imported display axes can differ from the GLB joint axes.
        U=np.array(pb.bone.matrix_local.to_3x3())
        align=R[n].T@U
        base=R[n].T@(R[p] if p else D.T)
        q0=None
        for i,t in enumerate(ts):
            delta=align.T@base@matrix(np.roll(Q[i],1))@align
            q=Matrix(delta).to_quaternion()
            if q0 and q.dot(q0)<0:q.negate()
            q0=q
            pb.rotation_quaternion=q
            pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            if loc is not None:
                v=next(o for o in g['nodes'] if o['name']==n)['translation']
                pb.location=Vector(align.T@base@(loc[i]-v))
                pb.keyframe_insert('location',frame=float(t),group=n)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    print('Baked',act.name,act.frame_range[:])
    arm.animation_data.action=None
export(bake)
arm.animation_data.action=bpy.data.actions['drop']
scene.frame_set(29)
arm.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/performance.blend'))
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
bpy.context.collection.objects.link(cam)
cam.data.type='ORTHO'
scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=720;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_specular_highlight=False
scene.display.shading.show_object_outline=False
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=True
for i,(name,t,dir,focus,size) in enumerate([('drop',29,-Y,V(0,0,-1.14),2.68),('leap',15,X,V(0,0,1.34),2.68),('cling',0,X-.77*Y+.44*Z,V(0,0,1.04),1.98),('die',90,Z+.33*X,V(0,.24,0),3.04)]):
    arm.animation_data.action=bpy.data.actions[name]
    scene.frame_set(t)
    d=unit(dir)
    up=unit(np.cross(d,np.cross(-Y if i==3 else Z,d)))
    cam.location=focus+d*5;cam.data.ortho_scale=size
    cam.rotation_euler=Matrix(np.array([np.cross(up,d),up,d]).T).to_euler()
    scene.render.filepath=os.path.abspath('tmp/proof%d.png'%i)
    bpy.ops.render.render(write_still=True)
print('Finished.')
