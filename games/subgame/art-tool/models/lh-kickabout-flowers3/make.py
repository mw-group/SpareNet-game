"""Rebuild in the project directory using node blender.mjs make.py
Inputs are the supplied rig refs/flowers3.glb and the original paint plate concept.png.
Optional passes after -- include ref, clay, check, art and poses.
"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ['tmp','out']:
    os.makedirs(folder, exist_ok=True)
sys.path.insert(0,root)
def path(p):return os.path.join(root,p)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('run',args,root)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.fps=24
bpy.ops.import_scene.gltf(filepath=path('refs/flowers3.glb'),bone_heuristic='BLENDER')
rig=bpy.data.objects['flowers3']; ob=bpy.data.objects['body']
rig.data.pose_position='REST'
def camera():
    c=bpy.data.cameras.new('render')
    c.type='ORTHO'
    o=bpy.data.objects.new('render',c);S.collection.objects.link(o); S.camera=o
    S.render.engine='BLENDER_WORKBENCH'
    sh=S.display.shading;sh.light='FLAT'; sh.color_type='VERTEX';sh.show_specular_highlight=False
    S.display.render_aa='8';S.render.film_transparent=True
    S.view_settings.view_transform='Standard'
    S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG'
    return o
def draw(o,az,h,center=(0,0,.825),width=420,height=680,scale=1.77,name='tmp/view.png'):
    t,a=math.radians(az),math.radians(h)
    d=Vector((math.sin(t)*math.cos(a),-math.cos(t)*math.cos(a),math.sin(a)))
    o.location=Vector(center)+d*6;o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    o.data.ortho_scale=scale*max(width/height,1)
    S.render.resolution_x=width;S.render.resolution_y=height
    S.render.filepath=path(name)
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    for b in rig.data.bones:print(b.name,*[np.round(v,5) for v in (b.head_local,b.tail_local)])
    for a in bpy.data.actions: print(a.name,a.frame_range[:])
    print(ob.matrix_world[:],ob.data.color_attributes.keys())
    c=camera()
    for i,angle in enumerate([0,90,180,270,42]): draw(c,angle,0 if i<4 else 15,width=440,name='tmp/ref%d.png'%i)
else:
    import build
    build.main(rig,ob)
