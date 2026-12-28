"""SP-CAT | Blender 5.1
Run with node blender.mjs make.py to build and validate the complete asset.
Optional modes after the script name:
  verify    Reimport the GLB and render the idle and expression controls.
  inspect   Render seven turntable and play views.
  stress    Inspect a raised arm and wide stride, outside the exported action.
  emote     Check the six selection portraits at close range.
  sweep     Check in-between expressions, also run on a full build.
  geo       Stop at the triangulated surface.
  atlas     Stop after the colour bake.
  reuse     Reuse the current colour bake while iterating on the rig.
  noexport  Leave the existing GLB untouched.
The two painted source images are concept.png and roster.png.
"""
import bpy,sys,os,math,shutil
import numpy as np
from mathutils import Vector
from math import sin,cos,pi,sqrt,atan2,exp
from pathlib import Path
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
(BASE/'tmp').mkdir(exist_ok=True)
(BASE/'out').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
def readpic(filename):
    im=bpy.data.images.load(str(BASE/filename),check_existing=False)
    w,h=im.size
    a=np.empty(h*w*4,np.float32);im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1]*255
def savepic(fn,a):
    h,w,d=a.shape
    im=bpy.data.images.new('print',width=w,height=h,alpha=True)
    rgb=np.ones((h,w,4),np.float32)
    rgb[:,:,:d]=np.clip(a[::-1]* (1/255.),0,1)
    im.pixels.foreach_set(rgb.ravel())
    im.filepath_raw=str(BASE/fn)
    im.file_format='PNG'; im.save();bpy.data.images.remove(im)
# Stages run in the same Blender scene and share the cage, chart and rig data.
def stage(file):
    file=BASE/(file+'.py')
    exec(compile(file.read_text(),str(file),'exec'),globals())

def main():
    if 'verify' in args:
        stage('roundtrip')
        return
    shutil.copyfile(BASE/'roster.png', BASE/'out/lineup.png')
    for file in ('cat','build','charts'):
        stage(file)
    if 'geo' in args:return
    stage('paint')
    if 'atlas' in args:return
    stage('simplify')
    stage('objects')
    if 'static' not in args:
        stage('rig')
        if 'sweep' in args or 'noexport' not in args:stage('sweep')
        if 'noexport' not in args:stage('validate')
    if 'skip' in args:return
    stage('studio')
    if set(args)&{'stress','inspect','static','emote'}:
        stage('proofs')
    else:
        stage('sheet')
        stage('notes')
main()
