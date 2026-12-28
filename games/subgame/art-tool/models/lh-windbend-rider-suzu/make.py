"""Run node blender.mjs make.py to build and check the GLB and render out/sheet.png.
The two original built-in image tool prompts are in concept.txt. The face bake
reads face.png directly. The reference supplies the rest matrices and key samples.
Use 'ref' for the original turnaround, 'look motion' for development views, or
'audit hide export' for extra clearance and visibility reports before export.
"""
import bpy,sys,os,math,struct,json,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians
D=os.path.dirname(os.path.abspath(__file__))
os.chdir(D)
sys.path.insert(0,D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=D+'/refs/rider-suzu.glb',bone_heuristic='BLENDER')
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
if 'ref' in args:
 print(args)
 for o in sc.objects:print(o.name,o.type,o.matrix_world, o.data.color_attributes.keys() if o.type=='MESH' else '')
 for b in rig.data.bones: print(b.name,rig.matrix_world @ b.head_local,rig.matrix_world@b.tail_local)
 for ac in bpy.data.actions: print(ac.name,ac.frame_range[:])
 sc.render.engine='BLENDER_WORKBENCH'
 sc.view_settings.view_transform='Standard'
 sh=sc.display.shading
 sh.light='FLAT'
 sh.color_type='VERTEX'
 sc.world=bpy.data.worlds.new('bg')
 sc.world.color=(0.25,0.29,0.34)
 cam=bpy.data.objects.new('camera',bpy.data.cameras.new('cam'))
 sc.collection.objects.link(cam)
 cam.data.type='ORTHO'
 cam.data.ortho_scale=2.6
 sc.camera=cam
 sc.render.resolution_percentage=100
 sc.render.resolution_x,sc.render.resolution_y=750,510
 for i,a in enumerate([0,90,180,270,42,147]):
  cam.rotation_euler=(radians(83 if i<4 else 69),0,radians(a))
  cam.location=Vector((0,-.04,1.02))+cam.rotation_euler.to_matrix()@Vector((0,0,6))
  sc.render.filepath=D+'/tmp/r%d.png'%i
  bpy.ops.render.render(write_still=True)
else:
 exec(open("build.py").read())
