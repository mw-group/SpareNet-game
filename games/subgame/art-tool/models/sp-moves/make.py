import sys, os, bpy, math, time
from mathutils import Matrix,Vector,Quaternion
HOME=os.path.dirname(os.path.abspath(__file__))
os.chdir(HOME)
sys.path.insert(0,HOME)
from glb import File
import numpy as np
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ref=File('refs/sp-cat.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/sp-cat.glb'),bone_heuristic='BLENDER')
scene=bpy.context.scene
scene.render.fps=30
rig=next(o for o in scene.objects if o.type=='ARMATURE')
rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
from stage import *
from moves import clips
from render import printsheet
from layouts import *
from pathlib import Path
import subprocess,shutil
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
path='out/sp-moves.glb'
if 'reel' in args:
    from reel import take
    take(path)
    subprocess.run([shutil.which('python3'),'reel.py'],check=True)
    sys.exit(0)
if 'study' in args:
    from studies import study
    study(Studio(ref,rig),args)
    sys.exit(0)
if 'sheet' not in args:
    studio=Studio(ref,rig)
    assert set(views)==set(clips)
    for name in views:
        n,loop,func=clips[name]
        studio.bake(name,[func(i) for i in range(n+1)],bool(loop))
    append_actions(ref,studio.clips,path)
if 'verify' not in args:
    # Render at double size for a clean silhouette at mobile resolution.
    printsheet(path,[('idle',1,0,4),('idle',1,-90,4),('idle',1,180,4),('aim',4,-38,6)],4,800,950,'tmp/turn',10)
    printsheet(path,panel_list,8,636,598,'tmp/frames',8)
    printsheet(path,[(name,f,180,34,4.8) for name,f in [('idle',14),('walk',18),('run',12),('knead',11),('aim',0),('throw',8),('slide',21),('glad',57)]],4,320,320,'tmp/play',6,distance=7)
    printsheet(path,[(name,f,angle,5) for name,f,angle in [('idle',50,0),('aim',4,-22),('dizzy',18,12),('glad',18,-22)]],4,420,502,'tmp/close',6,distance=2)
if 'sheet' not in args:
    from playback import playback
    playback(path,{b.name:np.array(b.matrix_local) for b in rig.data.bones})
# Blender uses its own Python. Use the workstation's existing Pillow for
# page layout and typography only, without a second Blender process.
py=shutil.which('python3') or '/opt/homebrew/bin/python3'
subprocess.run([py,'finish.py']+args,check=True)
