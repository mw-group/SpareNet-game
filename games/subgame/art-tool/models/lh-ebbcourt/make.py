"""Rebuild with node blender.mjs make.py
Optional passes: ref, clay, view, test (motion sheets), analyze, sheet.
The default pass bakes at twice the delivery resolution and verifies the GLB.
"""
import os,sys,math,bpy
from mathutils import Vector,Matrix
import numpy as np
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/man0a.glb'))
arm=next(o for o in scene.objects if o.type=='ARMATURE')
old=next(o for o in scene.objects if o.type=='MESH')
arm.data.pose_position='REST'
bpy.context.view_layer.update()
def screen(name,objects,center=(0,0,.9),height=2,w=1500,h=740,vertex=False):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT' if not vertex else 'STUDIO'
    sh.color_type='VERTEX' if vertex else 'TEXTURE'
    sh.show_specular_highlight=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('plain')
    sc.world.color=(.61,.71,.77)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=os.path.abspath(name+'.png')
    c=bpy.data.cameras.new('look');cam=bpy.data.objects.new('cam',c);sc.collection.objects.link(cam);sc.camera=cam
    cam.location=Vector(center)+Vector((0,-6,0));cam.rotation_euler=(math.pi/2,0,0)
    c.type='ORTHO';c.ortho_scale=height*w/h
    for ob in objects:ob.hide_render=False
    bpy.ops.render.render(write_still=True)
    for ob in objects:ob.hide_render=True
    bpy.data.objects.remove(cam,do_unlink=True)
def dupe(ob,angle,x=0,z=0):
    n=bpy.data.objects.new('view',ob.data);scene.collection.objects.link(n)
    n.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(math.radians(angle),4,'Z')@ob.matrix_world
    return n
if 'ref' in args:
    print(args,arm.name,old.name,old.matrix_world,arm.matrix_world,old.data.color_attributes.keys(),[(a.name,list(a.frame_range)) for a in bpy.data.actions])
    for b in arm.data.bones: print(b.name,*[round(c,4) for c in arm.matrix_world@b.head_local])
    old.hide_render=True
    screen('reference',[dupe(old,angle,(i-2)*.78) for i,angle in enumerate([0,90,180,270,35])],height=1.95,w=1750,h=850,vertex=True)
else:
    from athlete import build
    build(globals())
