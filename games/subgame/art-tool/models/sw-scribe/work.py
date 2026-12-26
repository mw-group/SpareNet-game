import bpy
from mathutils import Vector
from motion import *
def proof():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-scribe.glb'))
    arm=bpy.data.objects['sw-human']
    print('glTF',len(arm.data.bones),'joints',[(a.name,a.frame_range[:]) for a in bpy.data.actions],arm.animation_data.action)
    if arm.animation_data.action is None:arm.animation_data.action=next(a for a in bpy.data.actions if a.name.startswith('stay'))
    sc.frame_set(0)
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_object_outline=False
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_shadows=False
    sc.display.shading.show_cavity=False
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('W')
    sc.world.color=(.145,.135,.12)
    sc.render.resolution_percentage=100
    sc.render.resolution_x=900;sc.render.resolution_y=1100
    bpy.ops.object.camera_add(location=(-.65,-2.5,1.55))
    camera=bpy.context.object
    sc.camera=camera
    camera.rotation_euler=(Vector((0,-.19,.645))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=58
    sc.render.filepath=os.path.abspath('tmp/proof.png')
    bpy.ops.render.render(write_still=True)
