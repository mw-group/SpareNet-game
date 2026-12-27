"""Rebuild from the original paint folder with node blender.mjs make.py.
Then run python3 plates.py for the sheet and notes, outside the Blender time budget.
Pass -- studio to the Blender job for a Cycles reimport check.
"""
import bpy,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atlas
from mesh import saveglb
from props import *
start=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
atlas.build()
jpeg=Path('paint/set.jpg').read_bytes()
mat=bpy.data.materials.new('set');mat.use_nodes=True
tree=mat.node_tree
tree.nodes.clear()
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(Path('paint/set.jpg').resolve()))
em=tree.nodes.new('ShaderNodeEmission');outnode=tree.nodes.new('ShaderNodeOutputMaterial')
tree.links.new(tex.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],outnode.inputs[0])
builders=[winch,basket,frame,leaf,ring,broom,rail,gap]
models=[]
for b in builders:
    for far in (False,True):
        m=b(far)
        me=m.build(mat)
        saveglb(m,me,jpeg)
        models.append(m)
print('build elapsed',time.monotonic()-start)

# Verify Blender can open every finished binary independently. The contact sheet
# uses a second, standalone GLB reader so it does not depend on scene state.
for m in models:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result=bpy.ops.import_scene.gltf(filepath=str(Path('out',m.name+'.glb').resolve()))
    assert 'FINISHED' in result
    assert len(bpy.data.objects)==1
    ob=bpy.data.objects[0]
    assert ob.data.name=='hard' and len(ob.data.polygons)==m.tris
    assert ob.data.materials[0].name=='set'
    assert len(ob.data.uv_layers)==1
    assert abs(ob.matrix_world.translation.length)<1e-6
    ends=np.array([v.co[:] for v in ob.data.vertices])
    for fn in (np.min,np.max):
        assert np.allclose(fn(ends,axis=0),fn(m.pts,axis=0),atol=1.e-5)
print('All GLBs reimported',time.monotonic()-start)

def studio():
    """A separate Cycles check of the emission colours after Blender import."""
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=1440;sc.render.resolution_y=924;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.color=(.805,.774,.727)
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=16
    cam.location=(0,-16,0);cam.rotation_euler=(pi/2,0,0)
    for i,name in enumerate(('winch','basket','high-door','high-leaf','ring','broom','rimrail','rimgap')):
        for j in range(2):
            path=str(Path('out','sw-'+name+('-far' if j else '')+'.glb').resolve())
            bpy.ops.object.select_all(action='DESELECT')
            bpy.ops.import_scene.gltf(filepath=path)
            obj=bpy.context.selected_objects[0]
            from mathutils import Matrix
            mat=Matrix.Rotation(.27,4,'X')@Matrix.Rotation(-.46,4,'Z')
            pts=[mat@v.co for v in obj.data.vertices]
            mid=Vector([(min(a)+max(a))/2 for a in zip(*pts)])
            scale=min(3.72/(max(p.x for p in pts)-min(p.x for p in pts)),2.31/(max(p.z for p in pts)-min(p.z for p in pts)))
            dest=Vector((-6+4*(i%4),0,3.81-2.54*(i//4*2+j)))
            obj.matrix_world=Matrix.Translation(dest-mid*scale)@Matrix.Scale(scale,4)@mat
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(Path('tmp/cycles.png').resolve())
    bpy.ops.render.render(write_still=True)
if 'studio' in sys.argv:studio()
