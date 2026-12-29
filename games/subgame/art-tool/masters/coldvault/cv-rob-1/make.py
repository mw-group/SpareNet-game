import os,sys,bpy
from mathutils import Vector,Matrix,Quaternion
from math import *
import numpy as np
base=os.path.dirname(os.path.realpath(__file__))
os.chdir(base)
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
print('START',sys.argv,os.getcwd(),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=60
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/cv-moves.glb'),bone_heuristic='BLENDER',import_pack_images=False)
rig=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
 if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:]
rig.animation_data.action=None
rig.data.pose_position='REST'
def run(p):
 with open(p+'.py') as f:exec(compile(f.read(),p+'.py','exec'),globals())
if 'reload' in args:run('stage');run('export');run('reload');sys.exit(0)
run('cut')
run('suit')
run('kit')
run('portrait')
run('finish')
