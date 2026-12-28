from pathlib import Path
import bpy, sys, os, json, struct, math, numpy as np
from mathutils import Vector, Matrix
base = Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
models=['arc','coach','pistol']

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def render(file,w,h,scale,world=(.046,.063,.093)):
    s=bpy.context.scene
    cam=bpy.data.cameras.new('View')
    s.camera=bpy.data.objects.new('View',cam)
    s.collection.objects.link(s.camera)
    cam.type='ORTHO'
    cam.ortho_scale=scale
    s.camera.location=(0,0,8)
    s.world=bpy.data.worlds.new('Background')
    s.world.color=world
    s.render.engine='CYCLES'
    s.cycles.samples=20 if file.startswith('out') else 3
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.resolution_percentage=100
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(base/file)
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    bpy.ops.render.render(write_still=True)

def display(objs,v,center,x,y,size,angle=0):
    rot=Matrix.Rotation(angle,4,'Z') @ Vector(v).to_track_quat('Z','Y').inverted().to_matrix().to_4x4()
    for ob in objs:
        a=ob.copy()
        bpy.context.collection.objects.link(a)
        a.matrix_world=Matrix.Translation((x,y,0)) @ rot @ Matrix.Scale(size,4) @ Matrix.Translation(-Vector(center)) @ ob.matrix_world

def refs():
    clean()
    for n,name in enumerate(models):
        bpy.ops.import_scene.gltf(filepath=str(base/f'refs/hold-{name}.glb'))
        group=list(bpy.context.selected_objects)
        for o in group:
            mesh=o.data
            ca=mesh.color_attributes.active_color
            print(o.name,mesh.name,len(mesh.vertices),ca)
            if ca:
                arr=np.array([c.color_srgb[:3] for c in ca.data])
                print(np.unique((arr*255).round().astype(int),axis=0)[:30])
                m=o.active_material
                m.use_nodes=True
                t=m.node_tree
                node=t.nodes.new('ShaderNodeVertexColor')
                node.layer_name=ca.name
                em=t.nodes.new('ShaderNodeEmission')
                t.links.new(node.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],t.nodes.get('Material Output').inputs[0])
        for k,v in enumerate([(1,0,.25),(-1,-.6,.3),(-.36,1,.36),(0,-1,.2)]):
            display(group,v,(0,.15,-.1),(-1.5+k)*1.42,1.14-n*1.14,1.04)
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
    render('tmp/reference.png',1920,1156,5.68)
if 'refs' in args:refs()
elif "clearance" in args:
    import clearance;clearance.check()
elif "imports" in args:
    import delivery; delivery.roundtrip()
elif 'audit' in args:
    import audit; audit.run()
else:
    import studio
    studio.run(args)
