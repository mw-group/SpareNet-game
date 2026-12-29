import sys,os,bpy
sys.path.insert(0,os.getcwd())
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
import model,bake
from model import *
args=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--']
if not args:args=['bake','paint','export','studio','motion','sheet','scan','import']
bpy.ops.wm.read_factory_settings(use_empty=True)
if 'bake' in args:
 bpy.context.preferences.filepaths.save_version=0
 masters=[bake.high(f()) for f in (fixed,folding)]
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/masters.blend'),compress=True)
model.HIGH=False
forms=[fixed(),folding()]
density=pack(forms)
for i,b in enumerate(forms):
 b.obj()
 if 'bake' in args:bake.bake(masters[i],b)
def run(path):
 import subprocess
 subprocess.run(['python3',path],check=True)
if 'paint' in args:run('paint.py')
if 'clay' in args:
 import studio
 studio.clay(forms)
if 'review' in args:
 import studio
 studio.review(forms)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for b in forms:b.obj()
 studio.review(forms,True)
if 'inspect' in args:
 import rig
 rig.inspect()
if 'proof' in args or 'motion' in args:
 import studio
 studio.player(forms,'proof' in args)
if 'hands' in args:
 import studio
 studio.closeup(forms)
if 'export' in args:
 import export
 for b in forms:
  for vm in [True,False]:export.write(b,vm)
if 'scan' in args:
 import examine
 examine.scan(forms)
if 'touch' in args:
 import examine
 examine.contact(forms)
if 'studio' in args:
 import studio
 studio.panels(forms)
if 'fit' in args:
 import glove
 glove.solve(False);glove.solve(True)
if 'sheet' in args:run('plate.py')
if 'check' in args or 'sheet' in args:
 import verify
 records=verify.test()
 if 'sheet' in args:verify.notes(records)
if 'import' in args:
 import verify
 verify.imports()
if 'distance' in args:
 import studio
 studio.distances(forms)
