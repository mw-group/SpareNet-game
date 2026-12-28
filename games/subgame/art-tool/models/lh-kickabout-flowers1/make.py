"""Rebuild the figure and sheet with node blender.mjs make.py.
Inputs are refs/flowers1.glb and concept.png. The optional ref, test,
review, check and sheet arguments run focused studies or checks.
"""
import bpy,sys,os,math
import numpy as np
from math import pi
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args,base)
def import_model(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    global body,rig,sc
    sc=bpy.context.scene
    body=bpy.data.objects['body']
    rig=body.find_armature()
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def turn():
    print(body.matrix_world,rig.matrix_world)
    for b in rig.data.bones: print(b.name,tuple(round(c,5) for c in b.head_local),tuple(round(c,5) for c in b.tail_local))
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    print('colors',list(body.data.color_attributes.keys()))
    print('nla',list(rig.animation_data.nla_tracks.keys()))
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=1600
    sc.render.resolution_y=630
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    s=sc.display.shading
    s.light='STUDIO' if 'test' in args else 'FLAT'
    s.color_type='SINGLE' if 'test' in args else ('VERTEX' if 'ref' in args else 'TEXTURE')
    s.show_object_outline=False
    s.show_cavity=False
    s.background_type='WORLD'
    sc.world=bpy.data.worlds.new('w')
    sc.world.color=(.54,.57,.62)
    for i,a in enumerate([0,-90,180,-35 if 'ref' not in args else 270]):
        o=body.copy()
        o.modifiers.clear()
        o.parent=None
        sc.collection.objects.link(o)
        o.rotation_mode='XYZ'; o.rotation_euler[2]=math.radians(a)
        o.location.x=(i-1.5)*1.11
    body.hide_render=True
    rig.hide_render=True
    bpy.ops.object.camera_add(location=(0,-6,.78),rotation=(pi/2,0,0))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    sc.camera.data.ortho_scale=4.44
    sc.render.filepath=os.path.abspath('tmp/clay.png' if 'test' in args else ('tmp/original.png' if 'ref' in args else 'tmp/paint.png'))
    bpy.ops.render.render(write_still=True)
import_model('refs/flowers1.glb')
if 'ref' in args: turn()
elif "check" in args:
    import verify
    verify.compare()
elif "sheet" in args:
    import gltf,gallery
    import_model(gltf.path)
    gallery.sheet()
else:
    import mesh
    me=mesh.build(body)
    if "diag" in args:mesh.diagnose(me,True)
    if "test" in args:
        turn()
    else:
        mesh.unwrap(body)
        import bake,gltf,gallery,verify
        bake.paint(me)
        gltf.export(body)
        import_model(gltf.path)
        if 'review' in args:
            gallery.review()
            import_model(gltf.path)
        gallery.sheet()
        verify.compare()
