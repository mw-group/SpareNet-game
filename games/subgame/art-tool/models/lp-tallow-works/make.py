"""Run from the prop workspace with node blender.mjs make.py.
Pass -- followed by short model names to rebuild just those models, or -- sheet for presentation.
"""
import os,sys,bpy
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import atlas
atlas.bake()
import foundry
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for tag in ['boiler','vat','stove','press','counter','cabin','shelf']:
    if hasattr(foundry,tag) and (not args or tag in args):
        getattr(foundry,tag)()
if not args or 'sheet' in args:
    import presentation
    presentation.render()
    # Typesetting and binary comparison use the host's installed Pillow and NumPy.
    import subprocess
    subprocess.run(['python3','-B','finish.py'],check=True,cwd=os.getcwd())
