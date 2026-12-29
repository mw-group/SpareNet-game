"""Build the safe expert with node blender.mjs make.py from this directory.
Run with -- verify to re-import the GLBs and compare against refs/cv-moves.glb.

form.py defines the continuous cage and accessories in millimetres.
build.py assigns UV charts and skin weights. clearance.py relaxes the gear.
bake.py and colour.py transfer the dense sculpt and layer the paint sources.
stage.py directs the pose review, trim, export and contact sheet.
All intermediates go to tmp. Nothing in tmp is needed for a clean build.
"""
import bpy,os,sys
from mathutils import Vector,Matrix
import numpy as np
sys.path.insert(0, os.getcwd())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[x for x in args if x!='--']
production=not args
if production:args=['final','trim','export','sheet','review','depth']
for path in ('tmp','out'):os.makedirs(path,exist_ok=True)
if 'verify' in args:
 exec(open('import_test.py').read())
else:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/cv-moves.glb'),bone_heuristic='BLENDER')
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 for o in list(sc.objects):
  if o.type=='MESH': bpy.data.objects.remove(o,do_unlink=True)
 if 'inspect' in args:
  print(os.getcwd(),rig.matrix_world)
  for b in rig.data.bones:print(b.name,*(tuple(round(c*1000) for c in v) for v in [b.head_local,b.tail_local]))
  print('hold',rig.data.bones['hold.R'].matrix_local)
  print([(a.name, list(a.frame_range)) for a in bpy.data.actions])
  print('nla',rig.animation_data.action, len(rig.animation_data.nla_tracks))
 else:
  exec(open('build.py').read())
if production:
 args=['verify']
 exec(open('import_test.py').read(),{'args':args,'os':os,'np':np,'Vector':Vector,'Matrix':Matrix,'bpy':bpy})
if 'export' in args or 'verify' in args:exec(open('validate.py').read(),{})
