"""node blender.mjs make.py [-- build | proof | sheet | all]
One Blender unit is a metre. Source paintings, atlas, modelling and proofing are local.
"""
import bpy, os, sys, time, math, struct, json
import numpy as np
from math import pi, sin, cos, sqrt
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
args=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--']
job=args[0] if args else 'all'
start=time.monotonic()
def log(*s):print('%5.2fs'%(time.monotonic()-start),*s,flush=True)
def use(name):
    exec(compile(Path(name+'.py').read_text(),name+'.py','exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.render.image_settings.quality=97
sc.render.dither_intensity=0
sc.render.image_settings.color_mode='RGB'
for d in ('tmp','out'): Path(d).mkdir(exist_ok=True)
use('trims')
if job=='atlas': quit()
use('mesh')
use('models')
if job in ['all','build','verify']: publish()
if job in ['all','verify']: use('audit')
if job in ['all','proof','sheet','scene','studio']: use('views')
if job in ['all','verify']: use('recap')
log('Done')
