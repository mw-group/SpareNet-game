"""Rebuild all of the valley post buildings with node blender.mjs make.py"""
import os, sys, bpy, bmesh, mathutils, struct, json
from mathutils import Vector
from math import pi, sin, cos, hypot, atan2, sqrt, radians, ceil, floor
import numpy as np
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(f):exec(compile(open(f).read(),f,'exec'),globals())
def log(*p):print(*p,flush=True)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.dither_intensity=0
sc.render.image_settings.color_mode='RGB'
run('paint.py')
if 'paint' in args: writepic('tmp/first.png',atlas)
else:
    run('mesh.py')
    run('hall.py')
    run('tower.py')
    run('round.py')
    run('sails.py')
    run('distance.py')
    run('publish.py')
