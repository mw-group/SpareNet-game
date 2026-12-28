"""Build the final GLB, render the sheet from the reimported file and compare with the original.
Run with node blender.mjs make.py. Optional inspection modes after -- include
ref, clay, motion, probe and distance. Temporary renders go to tmp/.
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
from math import sin,cos,pi
import numpy as np
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/rider-goro.glb"))
arm=next(i for i in sc.objects if i.type=='ARMATURE')
arm.data.pose_position='REST'
bpy.context.view_layer.update()
def setupcam(x,y,w):
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
    sc.collection.objects.link(cam); sc.camera=cam
    cam.location=(0,-10,0);cam.rotation_euler[0]=pi/2
    cam.data.type='ORTHO';cam.data.ortho_scale=w
    sc.render.resolution_percentage=100;sc.render.resolution_x=x;sc.render.resolution_y=y
    sc.render.engine='BLENDER_WORKBENCH'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('bg');sc.world.color=(.68,.73,.8)
    sc.display.render_aa='16'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_specular_highlight=False;sh.show_object_outline=False
    sh.show_backface_culling=True
    return sh
def render(path):
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def ref():
    for b in arm.data.bones:print(b.name, list(np.round(arm.matrix_world@b.head_local,4)),list(np.round(arm.matrix_world@b.tail_local,4)))
    for a in bpy.data.actions:print(a.name,a.frame_range)
    print(arm.name,arm.matrix_world)
    sh=setupcam(1800,900,7.8)
    sh.light='STUDIO';sh.color_type='VERTEX';sh.show_backface_culling=False
    sh.show_cavity=True;sh.cavity_type='BOTH'
    for o in list(sc.objects):
        if o.type!='MESH':continue
        if o.name not in ('frame','frame-light'):o.hide_render=True;continue
        for j,(x,z,ang,tilt) in enumerate([(-3,1,0,0),(-1,1,-90,0),(1,1,180,0),(3,1,90,0),(-2.5,-1,-43,15),(0,-1,135,15),(2.5,-1,90,89)]):
            ob=bpy.data.objects.new('turn',o.data);sc.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Translation((0,0,-1))@o.matrix_world
        o.hide_render=True
    render('tmp/ref.png')
if 'ref' in sys.argv:ref()
def turn(objects,shaded=False):
    sh=setupcam(1920,1140,7.65)
    if shaded:
        sh.color_type='SINGLE';sh.single_color=(.85,.61,.45);sh.light='STUDIO';sh.show_cavity=True
        sh.cavity_type='BOTH'
    for o in objects:
        for j,(x,z,ang,tilt,scale) in enumerate([(-3,1,0,0,1.15),(-1.1,1,-90,0,1.1),(.96,1,180,0,1.15),(2.75,1,90,2,1),(-2.6,-1,-35,14,1.23),(.05,-1,138,17,1.2),(2.67,-1,178,28,.76)]):
            ob=bpy.data.objects.new('turn',o.data);sc.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation((x,0,z))@Matrix.Scale(scale,4)@Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Translation((0,0,-1.03))
        o.hide_render=True
    render('tmp/clay.png' if shaded else 'tmp/turn.png')
def main():
    for obj in list(sc.objects):
        if obj!=arm:bpy.data.objects.remove(obj,do_unlink=True)
    from form import rider,helmet,orient,V,F,charts
    rider();helmet()
    if not 'suit' in sys.argv:
        from machine import machine
        machine()
    orient()
    if 'probe' in sys.argv:import surfaces;surfaces.probe();return
    import motion
    motion.relax(arm,sc)
    if 'motion' in sys.argv:
        motion.check(arm,sc);return
    if 'clay' in sys.argv:
        m=bpy.data.meshes.new('sculpt');m.from_pydata(V,[],[f for t,f,u in F]);m.update()
        for p in m.polygons:p.use_smooth=True
        o=bpy.data.objects.new('preview',m);sc.collection.objects.link(o)
        turn([o],True);return
    import finish
    finish.run(arm,sc,turn,setupcam,render)
if 'ref' not in sys.argv:main()
if not any(k in sys.argv for k in ['clay','test','probe','motion','ref','study','suit']):
    import sheet
    sheet.posecheck(sc,setupcam,render)
    import audit
    audit.notes()
