"""Run node blender.mjs make.py to rebuild. Optional stages are described in BUILD.md."""
import os,sys,subprocess,shutil
from pathlib import Path
import bpy
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import craft,studio
for d in ['tmp','out']:Path(d).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
cmd=args[-1] if args else 'all'
def external(name):
 # Use the workstation Python for Pillow's JPEG writer, fonts and sheet layout.
 exe=Path('/opt/homebrew/bin/python3')
 if not exe.exists():exe=Path(shutil.which('python3'))
 env=os.environ.copy()
 for k in ('PYTHONHOME','PYTHONPATH'):env.pop(k,None)
 env.update(TMPDIR=str(root/'tmp'),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run([str(exe),name+'.py'],env=env,check=True)
if cmd in ('all','form','inspect'):
 craft.forge(cmd=='inspect')
if cmd=='world':
 craft.clear()
 atlas=craft.pack(craft.form.build(1))
 objs,_=craft.meshset(0,atlas)
 craft.collect(objs,'world')
if cmd in ('inspect','check','all','world'):
 import intersect
 intersect.report()
if cmd=='flat':studio.workcheck()
if cmd in ('all','bake'):external('paint')
if cmd in ('export','all','world'):
 import export
 export.generate()
if cmd in ('test','game','all'):studio.shooter(cmd!='test')
if cmd in ('all','product','world'):studio.product(True,('world',) if cmd=='world' else ('view','world'))
if cmd in ('all','world','validate'):
 external('verify')
 external('cover')
if cmd=='density':external('density')
if cmd in ('all','sheet'):external('sheet')
if cmd in ('all','sheet'):shutil.copyfile('NOTES.md','out/notes.md')
if cmd=='import-test':
 for asset in ('w-shotgun-auto','vm-shotgun-auto'):
  craft.clear()
  bpy.ops.import_scene.gltf(filepath=str(root/'out'/f'{asset}.glb'))
  objects=list(bpy.context.scene.objects)
  print('Importer extras',[(o.name,len(o.data.loop_triangles)) for o in objects if o.type=='MESH' and not o.name.startswith(('gun-','w-'))])
  print('round trip' ,asset,'triangles',sum(len(o.data.loop_triangles) for o in objects if o.type=='MESH' and o.name.startswith(('gun-','w-'))),'bones',sum(len(o.data.bones) for o in objects if o.type=='ARMATURE'),'actions',len(bpy.data.actions))
  if asset.startswith('w-'):
   o=objects[0];print('world',tuple(o.dimensions),tuple(o.location),min(v.co.y for v in o.data.vertices))
