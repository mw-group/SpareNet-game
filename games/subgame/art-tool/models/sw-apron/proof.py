import bpy,os
from mathutils import Vector
from math import radians
def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-apron.glb'),merge_vertices=True)
    sc=bpy.context.scene
    rig=next(ob for ob in sc.objects if ob.type=='ARMATURE')
    assert len(rig.data.bones)==32
    for ob in sc.objects:
        if ob.type=='MESH' and ob.name.startswith('apron-'):
            assert ob.find_armature()==rig
            print('reimport',ob.name,len(ob.data.polygons))
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False
    sc.display.shading.show_cavity=False
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_object_outline=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Grey')
    sc.world.color=(.28,.264,.25)
    sc.display.shading.background_type='WORLD'
    for im in bpy.data.images:
        if not im.packed_file and im.source=='FILE':im.pack()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/weigher.blend'))
    cam=bpy.data.cameras.new('Study')
    sc.camera=c=bpy.data.objects.new('Study',cam)
    sc.collection.objects.link(c)
    c.location=Vector((2.4,5.1,2.7))
    c.rotation_euler=(Vector((0,0,.92))-c.location).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO';cam.ortho_scale=2.0
    sc.render.resolution_x=900;sc.render.resolution_y=960;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
