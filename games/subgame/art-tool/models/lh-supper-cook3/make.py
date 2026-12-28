import os,sys,math,json,struct, time
import bpy, bmesh, mathutils
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import *
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
os.makedirs('tmp',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[-1] if args else 'build'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.join(root,'refs/cook3.glb'),bone_heuristic='BLENDER')
ob=bpy.data.objects['soft']; arm=bpy.data.objects['cook3']
arm.data.pose_position='REST'
bpy.context.view_layer.update()
if mode=='ref':
    print(ob.matrix_world,arm.matrix_world,ob.dimensions)
    for b in arm.data.bones:print(b.name, b.head_local, b.tail_local)
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    for g in ob.vertex_groups:
        pts=np.array([v.co[:] for v in ob.data.vertices if any(w.group==g.index and w.weight>.5 for w in v.groups)])
        if len(pts):print(g.name,pts.min(0),pts.max(0),pts.mean(0))
    cam=bpy.data.cameras.new('ortho');cam.type='ORTHO';cam.ortho_scale=4
    sc.camera=bpy.data.objects.new('view',cam);sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,-4,.56);sc.camera.rotation_euler=(pi/2,0,0)
    ob.modifiers.clear();ob.parent=None
    for i,a in enumerate([0,-90,180,90,-38]):
        o=ob.copy();sc.collection.objects.link(o);o.location.x=(i-2)*.8;o.rotation_mode="XYZ";o.rotation_euler.z=radians(a)
    ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='VERTEX';sh.show_shadows=False; sh.show_cavity=True
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('sky');sc.world.color=(.6,.76,.8)
    sc.render.resolution_x=1800;sc.render.resolution_y=600;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.join(root,'original.png')
    bpy.ops.render.render(write_still=True)
else:
    exec(open('build.py').read())
