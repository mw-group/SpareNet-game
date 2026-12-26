"""Gameplay distance on the imported armature. Called by make.py proof."""
import os,bpy
from mathutils import Vector
def proof():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('tmp/pendulum.blend'))
    sc=bpy.context.scene
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    for tr in arm.animation_data.nla_tracks:tr.mute=True
    c=bpy.data.objects.new('review',bpy.data.cameras.new('review'))
    sc.collection.objects.link(c)
    sc.camera=c
    c.location=(0,4.79,2.43)
    c.rotation_euler=(Vector((0,0,.92))-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.lens=35
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=768;sc.render.resolution_y=400
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.background_type='WORLD'
    sc.world=bpy.data.worlds.new('review');sc.world.color=(.027,.043,.061)
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa='16'
    for n in [1,2,3]:
        action=bpy.data.actions['pendulum-light%d'%n]
        arm.animation_data.action=action
        arm.animation_data.action_slot=action.slots[0]
        sc.frame_set(29,subframe=.4)
        sc.render.filepath=os.path.abspath('tmp/read%d.png'%n)
        bpy.ops.render.render(write_still=True)
