"""Build the complete horse, check the GLB and render the motion sheet.
Run with node blender.mjs make.py
The optional -- review pass also writes all-action and gameplay previews to tmp.
"""
import bpy, os, sys, math, json, struct
import numpy as np
from mathutils import Vector, Matrix
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def readglb(name):
    b=open(name,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
g0,b0=readglb("refs/sp-moves.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.join(root,'refs/sp-moves.glb'),bone_heuristic='BLENDER')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
    if o!=rig: bpy.data.objects.remove(o,do_unlink=True)
rig.animation_data.action=None
for tr in rig.animation_data.nla_tracks: tr.mute=True
def pose(action=None,fr=0):
    for p in rig.pose.bones: p.matrix_basis=Matrix.Identity(4)
    rig.animation_data.action=bpy.data.actions[action] if action else None
    sc.frame_set(fr)
def bones():
    return {b.name: b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
def load(name):
    exec(compile(open(name+'.py').read(),name+'.py','exec'),globals())

pose()
load('sculpt')
load('prep')
load('contacts')
load('fit')
load('finish')
load('prep')
load('checks')
load('paint')
load('bake')
if 'review' in args:
    load("contacts")
    load('tests')
load('deliver')
load('sheet')
load('game')
