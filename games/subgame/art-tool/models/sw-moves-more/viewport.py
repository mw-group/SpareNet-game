"""Optional Blender Workbench view for checking skinning against the GLB review camera."""
import os,bpy
from mathutils import Vector
from math import radians,sin,cos
def render():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    sc=bpy.context.scene; arm=bpy.data.objects['sw-human']
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=420;sc.render.resolution_y=440;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False;sc.view_settings.view_transform='Standard'
    shading=sc.display.shading;shading.light='FLAT';shading.color_type='TEXTURE'
    shading.show_object_outline=False;shading.show_shadows=False;shading.show_cavity=False;shading.show_specular_highlight=False
    sc.world=bpy.data.worlds.new('Backdrop')
    sc.world.color=(.018,.028,.044)
    shading.background_type='WORLD'
    for ob in [bpy.data.objects[n] for n in ('body','sword')]:
        nodes=ob.data.materials[0].node_tree.nodes
        nodes.active=next(nd for nd in nodes if nd.type=='TEX_IMAGE')
    camera=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    sc.collection.objects.link(camera);sc.camera=camera
    camera.data.type='ORTHO'
    for i,(n,t,az,scale,look) in enumerate([
        ('toss',0,0,2.07,Vector((0,0,.9))),
        ('toss',0,90,2.07,Vector((0,-.42,.9))),
        ('toss',0,180,2.07,Vector((0,0,.9))),
        ('toss',0,270,2.07,Vector((0,-.42,.9))),
        ('climb',8,221,2.58,Vector((0,0,1.29))),
        ('toss',9,223,2.65,Vector((0,0,1.18))),
        ('sit-down',42,254,1.61,Vector((0,0,.67))),
        ('wake',46,240,2.32,Vector((0,0,.71)))]):
        arm.animation_data.action=bpy.data.actions[n];sc.frame_set(t)
        camera.data.ortho_scale=scale
        camera.location=look+Vector((sin(radians(az))*5,-cos(radians(az))*5,.45 if i>3 else 0))
        camera.rotation_euler=(look-camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/check-%02d.png'%i)
        bpy.ops.render.render(write_still=True)
