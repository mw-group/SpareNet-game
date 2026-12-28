"""Build and verify with node blender.mjs make.py.
Other passes take one optional word after make.py
    ref       render the supplied blockout in rest pose
    check     render the new model from five angles and inspect the head
    game      game-distance views using the reimported model
    moves     five snapshots per action
    test      check posed triangles at 24 Hz
    spacing   check local face spacing and thickness
"""
import bpy, os, sys, math, numpy as np
from mathutils import Vector,Matrix
from math import pi, sin,cos
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
for folder in ('out','tmp'):
    os.makedirs(folder,exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=30
bpy.ops.import_scene.gltf(filepath=base+'/refs/man1a.glb',bone_heuristic='BLENDER')
obj=bpy.data.objects['soft']
arm=next(o for o in s.objects if o.type=='ARMATURE')
arm.data.pose_position='REST'
bpy.context.view_layer.update()
def render_scene(width,height,scale,center,path,samples=4):
    cam=bpy.data.cameras.new('View')
    cam.type='ORTHO';cam.ortho_scale=scale
    c=bpy.data.objects.new('View',cam);s.collection.objects.link(c)
    c.location=(center[0],-9,center[1]);c.rotation_euler=(pi/2,0,0)
    s.camera=c
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=False
    s.render.resolution_x=width;s.render.resolution_y=height;s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    s.render.filepath=base+'/'+path
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    bpy.ops.render.render(write_still=True)
def emiss(mat,src):
    nt=mat.node_tree;em=nt.nodes.new("ShaderNodeEmission")
    nt.links.new(src,em.inputs[0]);nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
if 'ref' in args:
    print(obj.matrix_world,arm.matrix_world)
    for b in arm.data.bones:print(b.name,list(arm.matrix_world@b.head_local),list(arm.matrix_world@b.tail_local))
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    print(obj.data.color_attributes.keys())
    m=obj.data.materials[0]
    n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=obj.data.color_attributes[0].name
    emiss(m,n.outputs[0])
    for i,a in enumerate([0,-90,180,90,-38]):
        o=bpy.data.objects.new(str(i),obj.data)
        s.collection.objects.link(o)
        o.matrix_world=Matrix.Translation((i*.78,0,0))@Matrix.Rotation(math.radians(a),4,'Z')@obj.matrix_world
    obj.hide_render=True
    render_scene(1800,920,3.9,(1.56,.89),'tmp/ref.png')
else:
    import model
    model.main(sys.modules['__main__'])
