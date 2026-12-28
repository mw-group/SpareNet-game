"""Rebuild all three outputs with node blender.mjs make.py
Optional passes after -- are ref, build, sheet, check, game, look and close.
"""
import bpy,sys,os,math
from mathutils import Vector, Matrix
import numpy as np
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def reset():
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
reset()
def read(f):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(f))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    return rig
def rendergrid(dest,views,cols,cell,scale,center):
    meshes=[o for o in scene.objects if o.type=='MESH' and o.name in ('frame','frame-light')]
    for o in scene.objects:o.hide_render=True
    dep=bpy.context.evaluated_depsgraph_get()
    for m in bpy.data.materials:
        if m.node_tree is None: continue
        nt=m.node_tree
        src=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
        if src is None:
            src=nt.nodes.new('ShaderNodeVertexColor')
        e=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(src.outputs[0],e.inputs[0])
        nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    rows=math.ceil(len(views)/cols)
    for o in meshes:
        data=bpy.data.meshes.new_from_object(o.evaluated_get(dep))
        for i,(az,ele) in enumerate(views):
            ob=bpy.data.objects.new('view',data)
            scene.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(((i%cols-cols*.5+.5)*scale,0,(rows*.5-i//cols-.5)*scale)) @ Matrix.Rotation(math.radians(ele),4,'X') @ Matrix.Rotation(-math.radians(az),4,'Z') @ Matrix.Translation(-Vector(center)) @ o.matrix_world
        o.hide_render=True
    bpy.ops.object.camera_add(location=(0,-15,0),rotation=(math.pi/2,0,0))
    c=scene.camera=bpy.context.object
    c.data.type='ORTHO';c.data.ortho_scale=scale*max(cols,rows)
    scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.world=bpy.data.worlds.new('paper')
    scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.78,.82,.86,1)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=cols*cell;scene.render.resolution_y=rows*cell
    scene.render.filepath=os.path.abspath(dest)
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    rig=read('refs/rider-kit.glb')
    print('args',args)
    for b in rig.data.bones:print(b.name, np.round(b.head_local,4),np.round(b.tail_local,4))
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    rendergrid('tmp/original.png',[(0,0),(90,0),(180,0),(-90,0),(40,20),(160,27)],3,500,2.4,(0,-.04,1.02))
elif 'test' in args:
    import model
    import build
    parts=build.orient()
    build.diagnostics(parts)
    import validate;validate.clearance()
elif 'sheet' in args or 'game' in args or 'angles' in args:
    import build,preview
    rig=read(build.result)
    if 'game' in args:preview.chase(rig)
    elif 'angles' in args:preview.angles(rig)
    else:preview.sheet(rig)
elif 'check' in args:
    import build,preview
    f=build.result
    rig=read(f)
    import validate,skin;skin.refine(rig);validate.movement();preview.actions(rig)
else:
    import build
    rig=read('refs/rider-kit.glb')
    parts=build.run(rig)
    if 'close' in args:
        rendergrid('tmp/close.png',[(0,0),(62,4),(180,32),(141,15)],2,670,.86,(0,-.074,1.41))
    elif 'look' in args:
        rendergrid('tmp/look.png',[(0,0),(90,0),(180,0),(-90,0),(37,12),(150,24)],3,594,2.32,(0,-.045,1.02))
    if 'close' not in args and 'look' not in args:
        import validate
        validate.clearance()
        validate.report(build.result)
        if 'build' not in args:
            reset()
            import preview
            preview.scene=scene
            rig=read(build.result)
            preview.sheet(rig)
