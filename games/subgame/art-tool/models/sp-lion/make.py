"""Rebuild the character, motion sheet and comparison.
Run from the project root with node blender.mjs make.py
Pass -- review for additional small multi-angle proofs under tmp/.
"""
import os,sys,bpy,math,numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(root/'refs/sp-moves.glb'),bone_heuristic='BLENDER')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
acts={a.name:a for a in bpy.data.actions}

(root/'tmp').mkdir(exist_ok=True)
(root/'out').mkdir(exist_ok=True)
def run(f):
    code=compile((root/(f+'.py')).read_text(),f+'.py','exec')
    exec(code,globals())

for stage in ['core','head','mane','body','relax','tweak','refine','mesh']:
    run(stage)
rig.animation_data_create()
run('depth')
run('fit')
run('finish')
run('round')
run('depth')
run('contact')
run('test')
run('paint')
run('objects')
if 'review' in args:
    run('review')
    proof('turns',turns,3,486,546)
run('export')
run('evalglb')
args.extend(['depth','all'])
run('depth')
run('boards')
run('checkfile')
