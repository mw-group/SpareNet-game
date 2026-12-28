"""Rebuild from the reference with node blender.mjs make.py
Optional passes after -- are source, form, paint hq, all motion, all distance,
all joints and all check. The default builds the full delivery.
"""
import bpy, sys, os
from math import pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or args==["--"]:args=["all"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.join(root,'refs/club1.glb'))
rig=bpy.data.objects['club1']
rig.data.pose_position='REST'
old=bpy.data.objects['soft']
bpy.context.view_layer.update()
reference_height=old.dimensions.z
def setup():
    scene.render.engine='BLENDER_WORKBENCH'
    s=scene.display.shading
    s.light='FLAT'
    s.color_type="VERTEX" if "source" in args else "TEXTURE" if "paint" in args or "all" in args else "SINGLE"
    if s.color_type=="SINGLE":
        s.light="STUDIO";s.show_cavity=True;s.cavity_type="BOTH"
    s.show_specular_highlight=False
    s.show_object_outline=False
    s.show_cavity=False
    s.show_shadows=False
    scene.display.render_aa='16'
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('paper')
    scene.world.color=(.25,.30,.34)
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    bpy.ops.object.camera_add()
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
def row(ob,angles,fname,w=1600,h=600,spacing=1.,center=.90):
    setup()
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.camera.data.ortho_scale=spacing*len(angles)
    scene.camera.location=(0,-6,center)
    scene.camera.rotation_euler=(pi/2,0,0)
    for i,a in enumerate(angles):
        clone=bpy.data.objects.new('preview',ob.data)
        scene.collection.objects.link(clone)
        clone.location.x=(i-(len(angles)-1)/2)*spacing
        clone.rotation_euler.z=a*pi/180
    ob.hide_render=True
    scene.render.filepath=os.path.join(root,fname)
    bpy.ops.render.render(write_still=True)
if 'source' in args:
    print('REF',rig.matrix_world,old.matrix_world,old.data.color_attributes.keys(),old.dimensions[:],len(old.data.vertices))
    for b in rig.data.bones:print(b.name,list(b.head_local),list(b.tail_local))
    for a in bpy.data.actions: print(a.name,a.frame_range[:])
    row(old,[0,90,180,270,40],'tmp/source.png',1900,760)
else:
    import sculpt
    sculpt.build()
