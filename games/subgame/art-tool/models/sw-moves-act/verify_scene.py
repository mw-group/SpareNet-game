import bpy,os
from mathutils import Vector,Matrix
from math import radians
from drape import *
def proof():
    # A temporary render rig outside the saved file.
    sc=bpy.context.scene
    sc.frame_set(0)
    sc.view_settings.view_transform='Standard'
    m=bpy.data.cameras.new('inspection');camera=bpy.data.objects.new('inspection',m)
    sc.collection.objects.link(camera)
    m.type='ORTHO';m.ortho_scale=8.5
    camera.location=(0,-5,.9);camera.rotation_euler=(radians(90),0,0);sc.camera=camera
    items=[]
    for name in ['body','sword']:
        source=bpy.data.objects[name]
        obj=source.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me=bpy.data.meshes.new_from_object(obj)
        print('preview',name,len(me.vertices),len(me.polygons))
        for i,angle_ in enumerate((0,90,180,144,-90)):
            ob=bpy.data.objects.new('view',me);sc.collection.objects.link(ob)
            ob.rotation_euler.z=radians(angle_);ob.location.x=(i-2)*1.69+(.42 if i==4 else -.27 if i==1 else 0)
        source.hide_render=True
    sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.render.resolution_percentage=100;sc.render.resolution_x=2040;sc.render.resolution_y=456
    sc.world=bpy.data.worlds.new('slate');sc.world.color=(.015,.028,.043)
    sc.render.filepath=os.path.abspath('tmp/standing.png')
    bpy.ops.render.render(write_still=True)
def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-moves-act.glb'))
    a=bpy.data.objects['sw-human']
    print('imported',len(a.data.bones),'bones',[(b.name,b.frame_range[:]) for b in bpy.data.actions])
    assert len(a.data.bones)==32 and len(bpy.data.actions)==14
    assert not any(o.type in ('CAMERA','LIGHT') for o in bpy.data.objects)
