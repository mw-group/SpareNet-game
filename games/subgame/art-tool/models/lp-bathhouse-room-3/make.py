import bpy, sys, os, shutil
from mathutils import Vector
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
python=shutil.which('python3') or '/opt/homebrew/bin/python3'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def setup():
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new("paper")
    scene.world.color=(.86,.81,.72)
    scene.render.film_transparent=False
    c=bpy.data.cameras.new('view')
    scene.camera=bpy.data.objects.new('view',c)
    scene.collection.objects.link(scene.camera)
    c.clip_start=.02
def render(file,eye,aim,w,h,mm=21,ortho=None):
    c=scene.camera
    c.location=eye
    c.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: c.data.ortho_scale=ortho
    c.data.lens=mm
    scene.render.filepath=str(base/'tmp'/file)
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    bpy.ops.render.render(write_still=True)
def emission(m,link):
    t=m.node_tree
    em=t.nodes.new('ShaderNodeEmission')
    t.links.new(link,em.inputs[0])
    t.links.new(em.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
def reference():
    bpy.ops.import_scene.gltf(filepath=str(base/'refs/room3.glb'))
    o=bpy.data.objects['hard']
    m=o.data.materials[0]
    print([a.name for a in o.data.color_attributes])
    n=m.node_tree.nodes.new('ShaderNodeVertexColor')
    n.layer_name=o.data.color_attributes[0].name
    emission(m,n.outputs[0])
    setup()
    render('old_top.png',(0,0,20),(0,0,0),780,960,ortho=12.8)
    render('old_34.png',(12,-20,12),(0,0,0),1100,800,ortho=19.7)
    render('old_play.png',(0,-5,1.48),(0,1,.28),1050,615)
    render('old_side.png',(4,0,1.35),(-3,0,.38),980,540)
if 'ref' in args: reference()
if 'ref' not in args:
    sys.path.insert(0,str(base))
    import model, subprocess
    model.build()
    if 'quick' not in args:
        subprocess.run([python,'paint.py'],check=True)
    M=bpy.data.meshes.new('hard')
    M.from_pydata(model.verts,[],model.faces)
    M.update()
    L=M.uv_layers.new(name='UVMap')
    for p,coords in zip(M.polygons,model.coords):
        for i,t in zip(p.loop_indices,coords):L.data[i].uv=t
    from inspectmesh import review
    review(M,model)
    if "check" in args:sys.exit(0)
    ob=bpy.data.objects.new('hard',M)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    mat=bpy.data.materials.new('solid')
    mat.use_nodes=True
    M.materials.append(mat)
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(base/'tmp/veranda.jpg'))
    sh=nodes.get('Principled BSDF')
    mat.node_tree.links.new(tex.outputs[0],sh.inputs['Base Color'])
    sh.inputs['Roughness'].default_value=.75
    if 'draft' not in args:
        assert model.count()<=11860
        bpy.ops.export_scene.gltf(filepath=str(base/'out/room3.glb'),export_format='GLB',use_selection=True,
         export_image_format='AUTO',export_texcoords=True,export_normals=True,export_yup=True,export_animations=False)
        # Render the round-tripped file with just the embedded base colour.
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=str(base/'out/room3.glb'))
        mat=bpy.data.objects['hard'].data.materials[0]
        tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    emission(mat,tex.outputs[0])
    setup()
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.cycles.samples=12
    render('pots.png',(1.30,-4.36,.782),(1.75,-5.695,.329),1050,693,29)
    render('wash.png',(-.86,-4.605,.892),(-1.7,-5.5,.224),990,722,36)
    render('roof.png',(6.76,-6.52,.62),(4.25,-5.72,-.23),1000,650,27)
    render('back.png',(-9.5,16,8.75),(0,0,.16),1240,800,ortho=18)
    render('left.png',(-1.65,2.4,1.48),(-2.7,-.3,.9),1180,680,19)
    scene.cycles.samples=16
    render('test.png',(15.6,-17,11.05),(0,0,.054),2520,1540,ortho=19.6)
    render('reverse.png',(-17,11,7.85),(0,0,.19),1520,894,ortho=19.6)
    render('front.png',(0,-17,4.4),(0,0,.27),1240,730,ortho=12.2)
    render('rear.png',(0,17,4.4),(0,0,.27),1240,730,ortho=12.2)
    render('right.png',(20,0,4.5),(0,0,.4),1200,470,ortho=15.8)
    render('study.png',(-.2,2.85,1.55),(-2.56,3.58,1.73),1380,730,34)
    render('play.png',(0,-5,1.48),(0,1,.28),1512,880)
    render('side.png',(-1.6,-.2,1.38),(2.7,0,1.16),1380,735,16)
    render('detail.png',(.55,-.15,1.66),(2.56,-.76,1.56),1200,750,27)

    if 'draft' not in args:
        subprocess.run([python, 'sheet.py'],check=True)
        subprocess.run([python, 'check.py'],check=True)
