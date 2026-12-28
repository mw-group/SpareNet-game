import bpy,os,sys,math
from mathutils import Vector,Matrix
import numpy as np
from math import *
sys.path.insert(0,os.getcwd())
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/kart-pim.glb'))
rig=next(o for o in scene.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
ref=next(o for o in scene.objects if o.type=='MESH')
bpy.context.view_layer.update()
print(args,ref.name,ref.matrix_world,rig.name,[(b.name,tuple(round(f,4) for f in b.head_local)) for b in rig.data.bones],[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
def refpics():
    for i,(angle,el) in enumerate([(0,0),(90,0),(180,0),(-90,0),(35,16),(145,17),(0,90),(0,-90)]):
        o=ref.copy()
        o.parent=None
        o.modifiers.clear()
        scene.collection.objects.link(o)
        o.matrix_world=Matrix.Translation((((i%4)-1.5)*2.24,0,(0.5-(i//4))*2.18))@Matrix.Rotation(-radians(el),4,'X')@Matrix.Rotation(radians(angle),4,'Z')@Matrix.Translation((0,0,-.92))@ref.matrix_world
    ref.hide_render=True
    bpy.ops.object.camera_add(location=(0,-15,0),rotation=(pi/2,0,0))
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
    scene.camera.data.ortho_scale=8.96
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=1800
    scene.render.resolution_y=875
    scene.render.resolution_percentage=100
    s=scene.display.shading
    s.light='STUDIO'
    s.color_type='VERTEX'
    s.show_cavity=True
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=os.path.abspath('tmp/reference.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    refpics()
else:
    import build
    tree=build.sculpt(ref,rig)
    if 'clay' in args:
        build.render([(0,0),(90,0),(180,0),(-90,0),(37,13),(147,18),(0,62),(180,-26)],'clay')
    if 'clay' not in args and 'info' not in args:
        import bake
        bake.bake(tree,args)
        bake.mat(ref)
        build.render([(0,0),(90,0),(180,0),(-90,0),(37,14),(147,18),(0,62),(180,-26)],'proof',520,520,4,2.12,True)
        import deliver
        deliver.encode(ref)
        print('verified',deliver.compare())
        if not args or 'poses' in args:
            import poses
            poses.inspect(rig,ref)
        if not args or 'sheet' in args:
            import poses
            poses.sheet(deliver.dest)
            import subprocess
            result=deliver.compare()
            subprocess.run(['python3','sheet.py',str(result[-2])],check=True)
            deliver.notes()
