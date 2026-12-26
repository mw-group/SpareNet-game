"""Blender Workbench check of the imported animation, with an unlit camera following the player."""
import bpy,os
from mathutils import Vector
from math import floor
def plates():
    sc=bpy.context.scene
    arm=bpy.data.objects['sw-human']
    light=bpy.data.cameras.new('Proof')
    camera=bpy.data.objects.new('Proof',light)
    sc.collection.objects.link(camera)
    sc.camera=camera
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False
    sc.display.shading.show_cavity=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.resolution_x=900;sc.render.resolution_y=720;sc.render.resolution_percentage=100
    arm.hide_render=True
    light.lens=47
    for tr in arm.animation_data.nla_tracks:tr.mute=True
    for idx,(key,t,cam,focus) in enumerate([
       ('light1',.471,(-2.95,4.2,2.32),(0,-.81,.87)),
       ('heavy',.34,(1.95,-4.7,1.79),(0,-.42,.94)),
       ('roll-hit',.33,(-3.02,4.1,2.07),(.26,-.67,.64)),
       ('glide',.587,(-1.98,-4.6,1.72),(-.09,0,1.09))]):
        clip=bpy.data.actions[('coat-stand-' if idx<3 else '')+key]
        arm.animation_data.action=clip
        arm.animation_data.action_slot=clip.slots[0]
        camera.location=cam
        camera.rotation_euler=(Vector(focus)-camera.location).to_track_quat('-Z','Y').to_euler()
        sc.frame_set(floor(30*t),subframe=30*t-floor(30*t))
        sc.render.filepath=os.path.abspath('tmp/view%d.png'%idx)
        bpy.ops.render.render(write_still=True)
