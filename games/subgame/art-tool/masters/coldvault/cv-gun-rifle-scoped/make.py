"""Rebuild from saved source art and references with node blender.mjs make.py
Optional passes are geo, bake, export, verify, clay, soft, flat, game and sheet.
"""
import bpy, os, sys, subprocess, shutil
sys.path.insert(0,os.getcwd())
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or 'all' in args:args=['geo','bake','export','verify','soft','flat','game','sheet']
bpy.ops.wm.read_factory_settings(use_empty=True)
import geometry
def helper(*args):
 env=os.environ.copy()
 for var in ['PYTHONHOME','PYTHONPATH','PYTHONEXECUTABLE']:env.pop(var,None)
 env.update(TMPDIR=os.path.abspath('tmp'),VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
 cmd='/opt/homebrew/bin/python3' if os.path.exists('/opt/homebrew/bin/python3') else shutil.which('python3')
 subprocess.run([cmd,*args],env=env,check=True)
if 'geo' in args or 'clay' in args:geometry.build()
if 'clay' in args:import studio;studio.clay()
if 'bake' in args:helper('textures.py','32')
if 'export' in args:helper('export.py')
if 'verify' in args:helper('verify.py')
if 'probe' in args:helper('-c','import numpy,PIL,shutil;print(shutil.which("clang++"))')
if set(args)&{'soft','flat','game','contact'}:
 import views
 if set(args)&{'soft','flat'}:views.views([q for q in args if q in ['soft','flat']])
 if set(args)&{'game','contact'}:views.views([q for q in args if q in ['game','contact']])
if 'sheet' in args:helper('sheet.py')
if 'sheet' in args:shutil.copyfile('report.md','out/notes.md')
if 'importcheck' in args:
 for prefix in ('w','vm'):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+prefix+'-rifle-scoped.glb'))
  meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
  arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
  print('Blender import',prefix,len(meshes),'meshes',len(arm),'armatures',len(bpy.data.actions),'actions')
  print([(o.name,len(o.data.polygons)) for o in meshes])
  if prefix=='vm':
   assert len(arm)==1 and len(arm[0].data.bones)==49 and len(bpy.data.actions)==11 and any(o.name=='lens' for o in meshes)
  else:assert len(meshes)==1 and not arm
