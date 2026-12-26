import bpy,os,math
from mathutils import Vector
def blender_check():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath("out/sw-ahead.glb"))
 print('reimport',[(a.name,list(a.frame_range)) for a in bpy.data.actions])
 print('objects',[(o.name,o.type) for o in sc.objects])
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 print('joints',len(arm.data.bones))
 # independent unlit render of a re-imported frame
 if not arm.animation_data:arm.animation_data_create()
 for t in arm.animation_data.nla_tracks:t.mute=True
 arm.animation_data.action=next(a for a in bpy.data.actions if 'talk' in a.name)
 sc.frame_set(25)
 cam=bpy.data.objects.new('test lens',bpy.data.cameras.new('test lens'))
 sc.collection.objects.link(cam)
 cam.location=(.22,-2.5,1.61)
 cam.rotation_euler=(Vector((0,-.24,.412))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=51;sc.camera=cam
 sc.render.resolution_x=800;sc.render.resolution_y=750;sc.render.resolution_percentage=100
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
 sc.world=bpy.data.worlds.new('proof');sc.world.color=(.08,.08,.08)
 sc.view_settings.view_transform='Standard'
 for m in bpy.data.materials:
  if m.node_tree:
   for n in m.node_tree.nodes:
    if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
 sc.render.filepath=os.path.abspath('tmp/blender.png')
 bpy.ops.render.render(write_still=True)
