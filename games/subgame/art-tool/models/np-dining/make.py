"""Run with node blender.mjs make.py to paint, build, render, audit and export.
Optional passes after the script name: check, piano, sheet, inspect, export, test.
The test pass reimports existing GLBs for perspective proofs in tmp.
"""
import bpy,os,sys,json,struct
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,sin,cos,sqrt
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)
Path("tmp").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
import paint
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
def atlas():
    rgb=paint.paint()
    img=bpy.data.images.new('Marquetry',1024,1024,alpha=False)
    c=np.ones((1024,1024,4),np.float32)
    c[:,:,:3]=rgb
    img.pixels.foreach_set(c.ravel())
    img.filepath_raw=str(ROOT/'tmp/hotel.jpg')
    img.file_format='JPEG'
    img.save(quality=99)
    return bpy.data.images.load(img.filepath_raw, check_existing=False)
image=atlas()
print('Painted', image, args)
from workshop import models,specs
for file in ['salon','cabinet','travel','hall']:
    __import__(file)
exec(compile(open('studio.py').read(),'studio.py','exec'))
if 'inspect' in args or not args:
    exec(compile(open('inspect_mesh.py').read(),'inspect_mesh.py','exec'))
if 'export' in args or not args:
    exec(compile(open('deliver.py').read(),'deliver.py','exec'))
if 'test' in args:
    exec(compile(open('roundtrip.py').read(),'roundtrip.py','exec'))
