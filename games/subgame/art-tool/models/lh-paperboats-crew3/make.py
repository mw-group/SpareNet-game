"""Run with node blender.mjs make.py. Optional ref, clay, close and draft modes."""
import bpy,bmesh,os,sys,math,numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,root)
os.chdir(root)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)

def load_rig(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    scene.view_settings.view_transform='Standard'
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['crew3']
    arm.data.pose_position='REST'
    return scene,arm,bpy.data.objects['soft']

def use_script(name):
    with open(name) as src:
        exec(compile(src.read(),name,'exec'),globals())

s,rig,soft=load_rig('refs/crew3.glb')
if 'ref' in sys.argv:
    use_script('views.py')
    views()
    sys.exit()

from form import P,W,faces,UV
me=bpy.data.meshes.new('new')
me.from_pydata(P/1000,[],faces)
me.update()
old=soft.data
soft.data=me
bpy.data.meshes.remove(old)
me.name='soft'
mat=bpy.data.materials['wax']
me.materials.append(mat)
soft.vertex_groups.clear()
for bone in rig.data.bones:
    g=soft.vertex_groups.new(name=bone.name)
    for ix,weights in enumerate(W):
        if bone.name in weights:g.add([ix],weights[bone.name],'REPLACE')
for poly in me.polygons:poly.use_smooth=True
layer=me.uv_layers.new(name='Paint')
layer.data.foreach_set('uv',np.float32(UV.ravel()/1024))
bm=bmesh.new()
bm.from_mesh(me)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
assert bm.calc_volume(signed=True)>0
bm.to_mesh(me)
bm.free()
me.update()

if 'clay' not in sys.argv:
    from paint import bake
    bake(me,mat)
if 'clay' in sys.argv or 'draft' in sys.argv:
    use_script('views.py')
    views(False)
else:
    from pack import export
    export(rig,soft)
    s,rig,soft=load_rig('out/lh-paperboats-crew3.glb')
    nodes=soft.active_material.node_tree.nodes
    nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
    use_script('check.py')
    verify_surface()
    use_script('photo.py')
    if 'close' in sys.argv:
        close()
        samples()
    use_script('sheet.py')
