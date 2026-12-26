"""Run node blender.mjs make.py to bake, check, and print. No modifications to the source asset."""
import bpy,sys,os
from pathlib import Path
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
sys.path.insert(0,str(BASE))
sys.dont_write_bytecode=True
from motion import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30
Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
if 'bake' in args or not args:
    from bake import bake
    bake()
if 'audit' in args or not args:
    from audit import audit
    audit()
if 'view' in args or 'proof' in args or not args:
    import printroom
    printroom.run('view' in args)
