"""Run node blender.mjs make.py to rebuild all three deliverables.
Uses original concept.png and face.png source paintings and the rig in refs.
Optional -- ref, -- poses or -- audit for isolated review passes.
"""
import bpy,os,sys,math,numpy as np
from mathutils import Vector,Matrix
from math import *
path=os.path.dirname(os.path.abspath(__file__))
os.chdir(path)
sys.path.insert(0,path)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(path,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=path+'/refs/flowers0.glb')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
body=next(o for o in scene.objects if o.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
if 'ref' in args:
 print(rig,rig.matrix_world,body,body.matrix_world,body.bound_box[:],body.data.color_attributes[:])
 for b in rig.data.bones:print(b.name,tuple(round(c,4) for c in b.head_local),tuple(round(c,4) for c in b.tail_local))
 print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
 scene.render.engine='BLENDER_WORKBENCH'
 s=scene.display.shading
 s.light='FLAT'
 s.color_type='VERTEX'
 s.show_specular_highlight=False
 scene.view_settings.view_transform='Standard'
 scene.render.film_transparent=True
 scene.render.resolution_x=1600
 scene.render.resolution_y=600
 scene.render.resolution_percentage=100
 bpy.ops.object.camera_add(location=(0,-5,.85),rotation=(pi/2,0,0))
 cam=scene.camera=bpy.context.object
 cam.data.type='ORTHO'
 cam.data.ortho_scale=5.2
 for i,a in enumerate([0,90,180,270,37]):
  o=body if i==0 else body.copy()
  if i: scene.collection.objects.link(o)
  o.modifiers.clear()
  o.parent=None
  o.location.x=(i-2)*1.03
  o.rotation_mode="XYZ"
  o.rotation_euler.z=radians(a)
 rig.hide_render=True
 scene.render.filepath=path+'/ref.png'
 bpy.ops.render.render(write_still=True)
else:
 import bake
 mesh,fit=bake.build(body)
 exec(open("quality.py").read())
 if 'audit' not in args:
  if 'fast' not in args:bake.paint(mesh,fit)
  final=not (set(args)-{'--'}) or 'final' in args
  if final:
   os.makedirs('out',exist_ok=True)
   import package_model
   package_model.write(body)
   package_model.check(fit)
   bpy.ops.wm.read_factory_settings(use_empty=True)
   scene=bpy.context.scene
   scene.render.fps=24
   bpy.ops.import_scene.gltf(filepath=os.path.abspath(package_model.dst),merge_vertices=True)
   rig=next(o for o in scene.objects if o.type=='ARMATURE')
   body=next(o for o in scene.objects if o.type=='MESH')
   rig.data.pose_position='REST'
   bpy.context.view_layer.update()
   mesh=body.data
   mesh.calc_loop_triangles()
   print('import',len(mesh.vertices),len(mesh.loop_triangles),[t.name for t in bpy.data.actions])
  exec(open('display.py').read())
