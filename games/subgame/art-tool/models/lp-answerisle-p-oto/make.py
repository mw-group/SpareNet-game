"""Build Oto with node blender.mjs make.py

Inputs: refs/p-oto.glb and the generated turnaround concept.png.
The turnaround provides source swatches and the portrait painting.
Optional preview modes after -- are ref, clay, pose, or test.
Pass -- export check for an extra geometry report.
"""
import bpy, os, sys, math, numpy as np
from mathutils import Vector, Matrix
from math import sin,cos,pi,radians
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/p-oto.glb'),bone_heuristic='BLENDER')
arm=bpy.data.objects['person']
body=bpy.data.objects['body']
print([(b.name,list(b.head_local),list(b.tail_local)) for b in arm.data.bones])
print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
arm.data.pose_position='REST'
def camera():
    cam=bpy.data.cameras.new('Preview'); ob=bpy.data.objects.new('Preview',cam)
    sc.collection.objects.link(ob); sc.camera=ob
    cam.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='VERTEX';sh.show_specular_highlight=False
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    return ob
def aim(ob,angle,tilt,center,scale,w,h):
    ob.rotation_euler=(radians(90-tilt),0,radians(angle))
    ob.location=Vector(center)+ob.rotation_euler.to_matrix()@Vector((0,0,8))
    ob.data.ortho_scale=scale
    sc.render.resolution_x=w;sc.render.resolution_y=h
def render(path):
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def ref():
    print(body.data.color_attributes[:],body.data.materials[:])
    cam=camera()
    for i,a in enumerate([0,56,180]):
        aim(cam,a,7,(0,0,.81),1.84,620,620)
        render('tmp/old%d.png'%i)
def script(name):
    exec(compile(open(name+'.py').read(),name+'.py','exec'),globals())
def build():
    script('form')
    if 'clay' not in args:script('atlas')
    script('deliver')
if 'ref' in args: ref()
else: build()
