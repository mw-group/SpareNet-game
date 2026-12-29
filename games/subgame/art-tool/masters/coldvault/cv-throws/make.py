"""Run with node blender.mjs make.py. Optional stages listed in all_stages."""
import os,sys,subprocess,bpy
sys.path.insert(0,os.getcwd())
from forms import *
all_stages='build paint world vm catalogue full actions sheet check'.split()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--'] or all_stages
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
ff=[Form(i) for i in range(4)]
for ob in ff:ob.build()
def external(*cmd):
 subprocess.run(['python3',*cmd],check=True)
if 'clay' in args:
 import studio
 studio.show(ff)
if 'build' in args:
 import bake
 bake.build(ff)
 for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
if 'paint' in args:external('finish.py','48')
if 'world' in args:
 from asset import File
 for k in range(4):File().model(k,False)
if 'vm' in args:
 import bake
 bake.flame()
 for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
 from asset import File
 for k in range(4):File().model(k,True)
if 'catalogue' in args:
 import render
 render.catalogue(True,'full' in args)
 render.catalogue(False,'full' in args)
if 'test' in args or 'actions' in args or 'pickup' in args:
 import render
 render.actions('test' in args,'pickup' in args)
if 'inspect' in args:import inspectpose
if 'audit' in args:
 from QA import audit
 for f in ff:audit(f)
if 'sheet' in args:external('sheet.py')
if 'check' in args:
 external('verify.py')
 external('uvcheck.py')
