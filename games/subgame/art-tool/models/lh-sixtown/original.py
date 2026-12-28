import bpy,os,sys,math,mathutils
import numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/man.glb"))
arm=bpy.data.objects['postman']
def reference():
    arm.data.pose_position="REST"
    bpy.context.view_layer.update()
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    for b in arm.data.bones: print(b.name,tuple(b.head_local),tuple(b.tail_local))
    for n in ['body','face']:
        o=bpy.data.objects[n]
        m=o.data
        print(n,len(m.polygons),o.matrix_world,list(m.attributes.keys()),o.dimensions[:])
        for g in o.vertex_groups:
            v=np.array([o.matrix_world@p.co for p in m.vertices if any(h.group==g.index and h.weight>.5 for h in p.groups)])
            if len(v):print(g.name,v.min(0),v.max(0))
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX'
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    bpy.ops.object.camera_add()
    cam=s.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=2.54
    s.render.resolution_x=512
    s.render.resolution_y=512
    s.render.resolution_percentage=100
    for i,deg in enumerate([0,90,180,270,38,145]):
        a=math.radians(deg)
        look=Vector((0,.025,1.14))
        cam.location=look+Vector((5*math.sin(a),-5*math.cos(a),3.8 if i>=4 else 0))
        cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=os.path.abspath('tmp/ref%d.png'%i)
        bpy.ops.render.render(write_still=True)
reference()
