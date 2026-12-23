"""The Briar Run buildings. From the project folder: node blender.mjs make.py"""
import bpy,bmesh,sys,os,mathutils,struct,json
import numpy as np
from mathutils import Vector
from math import pi,cos,sin,exp,hypot,sqrt,ceil,atan2,radians
from collections import Counter
def run(f):exec(compile(open(f+'.py').read(),f+'.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def log(*a): print(*a,flush=True)
for d in ('tmp','out'):os.makedirs(d,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.engine='CYCLES'
sc.cycles.samples=3
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(0,0,0)
sc.render.dither_intensity=0
def load(path,alpha=False):
    im=bpy.data.images.load(os.path.abspath(path))
    w,h=im.size[:]
    a=np.empty((h,w,4),'f')
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    return (a[::-1,:,:4 if alpha else 3]*255).copy()
def save(path,a):
    h,w=a.shape[:2]
    im=bpy.data.images.new('save',w,h,alpha=False,float_buffer=True)
    pixels=np.ones((h,w,4),'f')
    b=np.clip(a[:,:,:3]/255,0,1)
    pixels[::-1,:,:3]=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
    im.pixels.foreach_set(pixels.ravel());im.update()
    sc.render.image_settings.file_format='JPEG' if path.endswith('.jpg') else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    im.save_render(os.path.abspath(path),scene=sc)
    bpy.data.images.remove(im)
run('layout')
run('paint')
run('fit')
run('mesh')
run('houses')
run('round')
run('market')
run('studio')
run('distance')
run('delivery')
