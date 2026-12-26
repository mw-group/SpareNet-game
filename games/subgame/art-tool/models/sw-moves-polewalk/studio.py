"""Unlit close-ups and distance check on the actual Blender rig."""
import bpy, os
from mathutils import Vector
from math import sin,cos,radians
def shoot(arm):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=False
    scene.cycles.device='CPU'
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(cam);scene.camera=cam
    def expose(name,az,alt,focus,width,height,sz=0):
        scene.render.resolution_x=width
        scene.render.resolution_y=height
        a=radians(az);e=radians(alt)
        vec=Vector((-sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
        cam.location=Vector(focus)+vec*5
        cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
        if sz:
            cam.data.type='ORTHO';cam.data.ortho_scale=sz
        else:
            cam.data.type='PERSP';cam.data.lens=45
        scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
    arm.animation_data.action=bpy.data.actions['pole-ready']
    scene.frame_set(0)
    # A constant image scale at each station.
    for az,name,x,y,w in [(0,'front',-.05,0,620),(90,'side',0,-.485,1200),
                         (180,'back',-.05,0,620),(225,'angle',0,-.284,980)]:
        expose(name,az,0 if az!=225 else 9,(x,y,.855),w,920,max(w,920)/480)
    arm.animation_data.action=bpy.data.actions['pole-jog']
    arm.animation_data.action_slot=bpy.data.actions['pole-jog'].slots[0]
    scene.frame_set(4)
    expose('game',166,12,(0,0,.905),1100,730)
    bpy.data.objects.remove(cam,do_unlink=True)
