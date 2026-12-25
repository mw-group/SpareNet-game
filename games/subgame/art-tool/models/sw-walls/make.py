"""Run using node blender.mjs make.py [revise | sheet | paint | check | build | part name].
With no arguments, rebuild the atlas, all meshes, checks and presentation.
revise exports and tests only the three stackable revisions with the existing JPEG.
All dimensions are metres in Blender space. Source image coordinates start at top left.
"""
import bpy, os, sys, time
from pathlib import Path
import numpy as np
start=time.monotonic()
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
action=args[0] if args else 'all'
for directory in ['out','tmp']: Path(directory).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.resolution_percentage=100
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.dither_intensity=0.0

def elapsed():
    print('Time %.2fs' % (time.monotonic()-start),flush=True)
if action in ('all','build','paint') or not Path('tmp/ink.jpg').exists():
    import pigment
    pigment.bake()
    elapsed()
if action!='paint':
    import stone
    changed=['sw-'+k+suffix for k in ('wall-top','pillar','corner') for suffix in ('','-far')]
    parts=stone.models(changed if action=='revise' else args[1:] if action=='part' else
                       None if action in ('all','check','build','audit') else [])
    if action in ('all','build','part','revise'):
        for name,part in parts.items():
            part.export(name)
        elapsed()
    if action in ('all','check','build','audit','revise'):
        import inspect_gate
        inspect_gate.validate(parts,action=='revise')
        inspect_gate.report(parts,action=='revise')
        elapsed()
    if action in ('all','check','sheet','stage','proof','turn','review','plates','revise'):
        import show
        show.render(parts,action)
        elapsed()
