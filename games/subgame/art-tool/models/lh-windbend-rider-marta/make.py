import bpy,sys,os,math,json,struct
from mathutils import Vector,Quaternion,Matrix
import numpy as np
from math import *
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ('tmp','out'):
    os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s=bpy.context.scene
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global s
    s=bpy.context.scene
def load(path):
    clean()
    bpy.ops.import_scene.gltf(filepath=os.path.join(root,path))
    global rig,ms
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    ms=[o for o in s.objects if o.type=='MESH']
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def setup(typ='TEXTURE'):
    s.render.engine='BLENDER_WORKBENCH'
    d=s.display.shading
    d.light='FLAT'
    d.color_type=typ
    d.show_specular_highlight=False
    d.show_shadows=False
    d.show_cavity=False
    d.show_object_outline=False
    s.display.render_aa='16'
    s.render.film_transparent=True
    s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add()
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
    rig.hide_render=True
def render(fn,ang,el,w,h,scale,center,distance=10):
    c=s.camera
    c.rotation_euler=(radians(90-el),0,radians(ang))
    c.location=Vector(center)+c.rotation_euler.to_matrix()@Vector((0,0,distance))
    c.data.ortho_scale=scale
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=os.path.join(root,fn+'.png')
    bpy.ops.render.render(write_still=True)
def ref():
    for o in ms:
        print(o.name,o.matrix_world,len(o.data.polygons),list(o.data.color_attributes))
    for b in rig.data.bones:
        print(b.name, list(round(c,4) for c in rig.matrix_world@b.head_local),list(round(c,4) for c in rig.matrix_world@b.tail_local))
    for a in bpy.data.actions: print(a.name,a.frame_range)
    setup('VERTEX')
    for i,a in enumerate([0,90,180,270,48,146]):
        render('tmp/old%d'%i,a,0 if i<4 else 15,700,540,2.34,(0,0,1.02))
load('refs/rider-marta.glb')
def stress(prefix):
    exec(open('anim.py').read(),globals())
    moments([('fall',fr,ang,e) for fr,ang,e in [(10,56,7),(17,64,6),(23,-40,19),(32,15,4),(44,-46,24),(51,70,17)]]+[('stunt',13,ang,e) for ang,e in [(93,32),(143,20),(72,6)]],prefix)
if 'ref' in args:
    ref()
    stress('before')
import subprocess
def run(name):
    subprocess.run(['python3',name]+args,check=True,cwd=root)
dest='out/lh-windbend-rider-marta.glb'
if 'ref' not in args:
    import build
    shells=build.geom()
    if "inspect" in args:
        import testgeo
        testgeo.check()
        testgeo.motioncheck(rig,s)
    run('paint.py')
    build.write(dest)
    load(dest)
    setup()
    for i,a in enumerate([0,90,180,270,-51,147]):
        render('tmp/new%d'%i,a,0 if i<4 else 12,1504,1168,2.26,(0,0,1.021))
    render('tmp/detail0',-12,2,640,540,.407,(0,-.2,1.592))
    render('tmp/detail1',39,-6,640,540,.407,(.327,-.414,.982))
    render('tmp/detail2',23,5,640,540,.44,(.24,-.07,.84))
    render('tmp/detail3',128,12,640,540,.52,(.176,.289,.455))
    if 'inspect' in args:
        s.camera.data.type='PERSP'
        s.camera.data.lens=40
        for i,dist in enumerate([3.,4.,5.]):
            render('tmp/race%d'%i,178-8*i,14,512,384,1,(0,0,.89),dist)
        s.camera.data.type='ORTHO'
    exec(open('anim.py').read())
    moments()
    if "inspect" in args:stress("after")

    run('sheet.py')
    run('verify.py')
