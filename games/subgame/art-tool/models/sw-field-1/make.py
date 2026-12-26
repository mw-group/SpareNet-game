"""Build all Dropfields I assets from the original paint plates.
    node blender.mjs make.py           full delivery
    node blender.mjs make.py build     meshes, atlas, checks and notes
    node blender.mjs make.py sheet     reimport existing GLBs and render the sheet
    node blender.mjs make.py check     rebuild, verify and render the inspection views
    node blender.mjs make.py proof     inspection views from existing GLBs
"""
import os,sys,time,subprocess
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
started=time.monotonic()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=(args or ['all'])[0]
assert mode in ('all','build','check','sheet','proof')
def local(script,*arguments):
    subprocess.run(['/opt/homebrew/bin/python3',script]+list(arguments),check=True)
for directory in ('out','tmp'):
    Path(directory).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if mode in ('build','all','check'):
    local('atlas.py')
    import models
    for name in ['leaf','clock','wardrobe','chair','chairs','bed','heap','heap_top']:
        for far in (False,True):getattr(models,name)(far)
    local('validate.py')
if mode in ('all','check','sheet','proof'):
    import studio
    studio.run(mode)
print('Elapsed',time.monotonic()-started)
