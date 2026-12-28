import os,sys,bpy,math
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,ROOT)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print("Arguments",args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def look(path,eye,at,lens=18,w=1100,h=600,ortho=None):
    if scene.camera is None:
        bpy.ops.object.camera_add()
        scene.camera=bpy.context.object
    c=scene.camera
    c.location=eye
    c.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: c.data.ortho_scale=ortho
    c.data.lens=lens
    c.data.clip_start=.015
    scene.render.engine='CYCLES'
    scene.cycles.samples=18 if path in ("tmp/hero","tmp/reverse","tmp/detail") else 4
    scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath(path+'.png')
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    bpy.ops.render.render(write_still=True)
def read_file(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    for o in list(scene.objects):
        if o.type!='MESH':continue
        m=o.data.materials[0]
        n=m.node_tree.nodes
        l=m.node_tree.links
        tex=next((nd for nd in n if nd.type=='TEX_IMAGE'),None)
        if not tex:
            tex=n.new('ShaderNodeVertexColor')
            tex.layer_name=o.data.color_attributes[0].name
        node=n.new('ShaderNodeEmission')
        l.new(tex.outputs[0],node.inputs[0])
        l.new(node.outputs[0],next(nd for nd in n if nd.type=='OUTPUT_MATERIAL').inputs[0])
if 'ref' in args:
    read_file('refs/hall2.glb')
    look('tmp/ref_a',(0,-21,1.46),(0,-4,1.2))
    look('tmp/ref_b',(0,6.8,1.35),(0,-6,1.25))
    look('tmp/ref_c',(0,-8,1.5),(0,6,1.15))
    look('tmp/ref_d',(0,-3,1.3),(0.2,-18,1.1))
if 'ref' not in args:
    import paint
    if 'fast' not in args:paint.bake()
if 'ref' not in args and 'paint' not in args:
    if 'read' not in args:
        import craft
        craft.build()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
    read_file('out/hall2.glb')
    world=scene.world=bpy.data.worlds.new('Plain backdrop')
    world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.93,.802,.643,1)
    look('tmp/near',(.07,4.47,1.16),(0,-3,.98),24,1500,850)
    look('tmp/game',(0,.69,1.04),(0,-6,.96),19,1280,700)
    look('tmp/rack',(.19,2.93,1.18),(1.35,1.6,.37),33,1040,680)
    look('tmp/back',(-.35,-16.9,1.45),(.14,-5,.96),21)
    look('tmp/edge',(-1.29,-2.27,1.3),(-2.83,-4.25,1.04),19)
    look('tmp/goal',(.07,-14.8,1.10),(0,-17.5,.86),25,1100,660)
    if 'checks' in args:
        look('tmp/three',(2.34,-20.97,1.68),(-.53,-17.9,.9),25)
        look('tmp/left',(-4.92,-16.93,1.36),(-.15,-19,.82),29)
        look('tmp/right',(4.93,-19.87,1.41),(-.15,-18.5,.84),29)
        look('tmp/deck',(3.66,-1.71,1.05),(2.04,-4.77,.87),27)
        look('tmp/pole',(1.93,-.32,2.64),(2.83,-1.27,2.68),27)
        look('tmp/side',(-8.5,-9.1,2.55),(0,-8.9,1.06),22)
        look('tmp/alt',(10.6,-6.2,2.77),(0,-6.25,.6),16)
        import diagnose
        diagnose.scan()
    import show
    show.shots(scene,look)
    import verify
    verify.compare()
