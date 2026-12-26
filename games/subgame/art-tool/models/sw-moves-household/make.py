"""Rebuild with node blender.mjs make.py
Optional -- poses, -- proofs, -- test, -- import, or -- close for one stage.
"""
import sys,os,bpy,subprocess
sys.dont_write_bytecode=True
here=os.getcwd()
sys.path[:0]=[here,os.path.join(here,'refs')]
args=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
args.discard('--')
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
if not args or 'poses' in args:
    from archive import bake
    bake()
if not args or 'test' in args:
    from collision import tests
    tests()
if not args or args.intersection({'proofs','close'}):
    from theatre import prove
    prove()
    if 'close' not in args:subprocess.run(['python3','-B','pages.py'],check=True)
if not args or 'import' in args:
    from roundtrip import run
    run()
if not args:
    subprocess.run(['python3','-B','audit.py'],check=True)
