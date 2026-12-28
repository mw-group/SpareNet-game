"""Rebuild with node blender.mjs make.py from the project directory.

Inputs are refs/man2.glb and the original design artwork in concept.png.
The default build creates the atlas from scratch, exports the skinned mesh,
audits the binary, evaluates all actions and renders the reimported asset.
Optional stages are ref, clay, draft, look, poses and check.
"""
import bpy,os,sys,math,numpy as np, mathutils as mu
from math import sin,cos,pi,radians
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
for folder in ['tmp','out']:
    os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context
scene=C.scene
scene.render.fps=24
def load(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    return rig,bpy.data.objects['soft']
def material(m,im=None):
    m.use_nodes=True
    n=m.node_tree.nodes
    n.clear()
    out=n.new('ShaderNodeOutputMaterial')
    em=n.new("ShaderNodeEmission")
    tx=n.new('ShaderNodeTexImage' if im else 'ShaderNodeVertexColor')
    if im: tx.image=im
    m.node_tree.links.new(tx.outputs[0],em.inputs[0])
    m.node_tree.links.new(em.outputs[0],out.inputs[0])
def render(name,w,h,ortho,focus,samples=3,angle=0,pitch=0,alpha=False):
    data=bpy.data.cameras.new('View')
    cam=bpy.data.objects.new('View',data)
    scene.collection.objects.link(cam)
    data.type='ORTHO'
    data.ortho_scale=ortho
    cam.rotation_euler=(radians(90-pitch),0,radians(angle))
    cam.location=mu.Vector(focus)+cam.rotation_euler.to_matrix() @ mu.Vector((0,0,8))
    scene.camera=cam
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.film_transparent=alpha
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.color=(.72,.8,.82)
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=os.path.abspath(name+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)
def show(obj,angles,spacing=0.82):
    C.view_layer.update()
    for i,a in enumerate(angles):
        draw=bpy.data.objects.new("view"+str(i),obj.data)
        scene.collection.objects.link(draw)
        draw.rotation_euler=(0,0,-radians(a))
        draw.location.x=(i-(len(angles)-1)/2)*spacing
    obj.hide_render=True
if 'ref' in argv:
    rig,obj=load('refs/man2.glb')
    print('rig',rig.name,rig.matrix_world,obj.matrix_world)
    print([(b.name,tuple(round(y,5) for y in rig.matrix_world@b.head_local),tuple(round(y,5) for y in rig.matrix_world@b.tail_local)) for b in rig.data.bones])
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print(obj.data.color_attributes[:])
    material(obj.data.materials[0])
    show(obj,[0,90,180,-90,-38])
    render('reference',1900,700,4.10,(0,0,.70))
else:
    exec(open('build.py').read())
