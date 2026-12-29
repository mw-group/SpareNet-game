"""Canyon Vault | quartermaster. Run node blender.mjs make.py to build both tiers."""
import os, sys, math, time, json, struct,gc
from math import sin, cos, pi, exp, radians as rad
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
DIR=Path(__file__).resolve().parent
os.chdir(DIR)
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('out/lineup.png').write_bytes(Path('refs/lineup.png').read_bytes())
started=time.time()
def log(*s):print('%.2fs'%(time.time()-started),*s,flush=True)
log('Canyon Vault',args,bpy.app.version)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def stage(name):
    p=DIR/(name+'.py')
    exec(compile(p.read_text(),str(p),'exec'),globals())
def active(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    sc.view_layers[0].objects.active=ob
lite=False
stage('surface')
stage('uniform')
stage('portrait')
stage('equipment')
if 'probe' in args:
    for h,r in enumerate(hatloops):
        print(h,[tuple(round(g,1) for g in verts[k]) for k in r[5:12]])
    for i,row in enumerate(torso):
        if i>14:break
        print(i,[tuple(round(g,1) for g in verts[k]) if k!=None else None for k in row[:7]])
    print([verts[glass[16,j,1]] for j in range(3)])
else:
    stage('atelier')
