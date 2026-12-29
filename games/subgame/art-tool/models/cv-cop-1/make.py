"""Build the Canyon Vault team lead in Blender. Run with node blender.mjs make.py"""
import os, sys, math, time, json, struct
from math import sin, cos, pi, exp, radians as rad
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
DIR=Path(__file__).resolve().parent
os.chdir(DIR)
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
Path('out/lineup.png').write_bytes(Path('refs/lineup.png').read_bytes())
Path('out/notes.md').write_bytes(Path('notes.md').read_bytes())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Canyon Vault',DIR,args, bpy.app.version,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def stage(name):
    p=DIR/(name+'.py')
    exec(compile(p.read_text(),str(p),'exec'),globals())
stage('surface')
stage('uniform')
stage('portrait')
stage('equipment')
stage('bake')
stage('rig')
stage('finish')
