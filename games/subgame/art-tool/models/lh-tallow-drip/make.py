import os,sys,bpy,math
from mathutils import Vector
from math import pi,cos,sin
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/drip.glb"))
rig=bpy.data.objects["drip"]
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def cam_render(file,obs,angles,w,h,scale,z,tilt=0,vertex=False):
    sc.render.engine="BLENDER_WORKBENCH"
    sc.display.shading.light="FLAT"
    sc.display.shading.color_type='VERTEX' if vertex else 'TEXTURE'
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_object_outline=False
    sc.display.render_aa='16'
    sc.world=bpy.data.worlds.new("Dusk")
    sc.world.color=(.007,.013,.024) if 'far' in args else (.054,.077,.11)
    sc.display.shading.background_type='WORLD'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    camera=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    sc.collection.objects.link(camera)
    sc.camera=camera
    camera.data.type='ORTHO'
    camera.data.ortho_scale=scale
    lens=max(10,scale*1.5)
    camera.data.clip_end=lens*4
    camera.location=(0,-lens*cos(tilt),z+lens*sin(tilt))
    camera.rotation_euler=(pi/2-tilt,0,0)
    for i,a in enumerate(angles):
        for ob in obs:
            c=bpy.data.objects.new('model',ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy())
            sc.collection.objects.link(c)
            c.rotation_euler.z=a*pi/180
            c.location.x=(i-(len(angles)-1)/2)*scale/len(angles)
    for ob in obs:ob.hide_render=True
    sc.render.filepath=os.path.abspath(file)
    bpy.ops.render.render(write_still=True)
if "ref" in args:
    for b in rig.data.bones:print(b.name, b.head_local,b.tail_local)
    for a in bpy.data.actions:print(a.name,a.frame_range)
    obs=[bpy.data.objects[k] for k in ['body','glow']]
    for ob in obs:
        me=ob.data
        print(ob.name,ob.dimensions[:],ob.bound_box[0][:],ob.bound_box[6][:],len(me.polygons),list(me.color_attributes))
        for g in ob.vertex_groups:
            v=np.array([p.co[:] for p in me.vertices if any(i.group==g.index and i.weight>.49 for i in p.groups)])
            if len(v): print(g.name,len(v),v.min(0).round(4),v.max(0).round(4))
    cam_render('old.png',obs,[0,90,180,270,42],2000,690,6.4,1,.04,True)
else:
    exec(open('build.py').read())
