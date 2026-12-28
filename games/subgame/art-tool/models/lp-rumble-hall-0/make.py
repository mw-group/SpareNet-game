"""Rebuild hall0 in Blender 5.1 with node blender.mjs make.py.
Options ref, draft, views and check are useful for inspecting construction.
Only quick reuses the previous baked JPEG. All paths are relative to this script.
"""
import bpy, os, sys
from mathutils import Vector
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
(root/"tmp").mkdir(exist_ok=True)
(root/"out").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def empty():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def camera():
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Studio')
    if not sc.world.node_tree:sc.world.use_nodes=True
    sc.world.color=(0.77,0.77,0.72)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    c=bpy.data.cameras.new('View')
    ob=bpy.data.objects.new('View',c);sc.collection.objects.link(ob)
    sc.camera=ob
def render(name,pos,target,lens=25,w=1000,h=560,ortho=0):
    sc=bpy.context.scene
    ob=sc.camera
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ob.data.lens=lens
    ob.data.type='ORTHO' if ortho else 'PERSP'
    if ortho:ob.data.ortho_scale=ortho
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(root/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
def refs():
    empty()
    bpy.ops.import_scene.gltf(filepath=str(root/'refs/hall0.glb'))
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        mat=ob.data.materials[0]
        n=mat.node_tree.nodes; link=mat.node_tree.links.new
        col=n.new('ShaderNodeVertexColor'); col.layer_name=ob.data.color_attributes[0].name
        e=n.new('ShaderNodeEmission')
        link(col.outputs[0],e.inputs[0]);link(e.outputs[0],n.get('Material Output').inputs[0])
    camera()
    render('ref_front',(0,-21.5,1.4),(0,2,1.3),26)
    render('ref_back',(.35,6,1.43),(0,-20,1.3),22)
    render('ref_angle',(-2.5,-15,1.8),(2.5,-6,1.45),21)
    render('ref_ortho',(16,-31,14),(0,-7.6,1.4),w=1050,h=680,ortho=31)
if 'ref' in args: refs()
def lit_preview():
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        nt=mat.node_tree
        tex=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
        if tex:
            emit=nt.nodes.new('ShaderNodeEmission')
            nt.links.new(tex.outputs[0],emit.inputs[0])
            nt.links.new(emit.outputs[0],nt.nodes.get('Material Output').inputs[0])
    camera()
    sc=bpy.context.scene
    sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.795,.739,.683,1)
    sc.cycles.samples=6
def preview():
    lit_preview()
    render('player',(.12,5.12,1.41),(0,-8,1.44),24,1360,848)
    render('near',(-.32,3.55,1.02),(.47,-1.2,.96),23,1120,734)
    render('side',(-4.22,-1.47,1.7),(.01,-6.89,1.38),23,1000,620)
    render('detail',(.32,3.56,.95),(1.35,1.63,.4),46,1180,660)
    render('setter',(-.8,-14.3,.938),(0,-17.5,.84),34,1000,684)
    render('cargo',(.22,-5.98,1.34),(-2.2,-4.83,.43),37,854,510)
def build():
    empty()
    import palette as P,pier as G
    if 'quick' not in args:
        P.grain_init()
        P.floor_paint()
        P.archwood()
        P.decor()
        P.finish()
    im=bpy.data.images.load(str(root/'tmp/Wharf.jpg'))
    for fun in ['floor','arches','lights','cargo','rings','returner','pins','fittings','deck']:
        getattr(G,fun)()
        print(fun,G.M.count,G.L.count)
    G.M.make('hard','hard','solid',im)
    G.L.make('hard-light','hard.001','lit_shine',im)
    if 'check' in args or not args:
        import check
        check.geometry()
    if 'draft' in args:preview()
    if 'draft' not in args:ship()
def ship():
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        nt=mat.node_tree
        tex=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
        if tex:nt.links.new(tex.outputs['Color'],nt.nodes.get('Material Output').inputs['Surface'])
    bpy.ops.export_scene.gltf(filepath=str(root/'out/hall0.glb'),export_format='GLB',
        export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO',
        export_yup=True,export_draco_mesh_compression_enable=False,export_cameras=False,export_lights=False,
        export_morph=False,export_animations=False,export_skins=False,export_jpeg_quality=97)
    from check import single_sampler
    single_sampler()
    if 'export' in args:return
    if 'views' not in args:
        from check import validate
        validate()
    reopen()
def reopen():
    empty()
    bpy.ops.import_scene.gltf(filepath=str(root/'out/hall0.glb'))
    lit_preview()
    if 'views' in args:
        render('front',(.0,-23.25,1.96),(0,-12,1.55),18,1000,600)
        render('reverse',(3.43,-22.9,3.46),(.10,-14,1.15),23,1040,620)
        render('broadside',(-11,-7.6,2.3),(0,-7.6,1.2),w=1320,h=265,ortho=35.6)
        render('broadside2',(13,-7.6,4.3),(0,-7.6,1.2),w=1320,h=286,ortho=35.6)
        render('overview',(-19,-20,10),(0,-7.6,.81),w=1440,h=535,ortho=35)
        render('bowler',(.28,5.56,1.44),(0,-10,1.30),25,1300,852)
        render('hoops',(-1.17,-5.89,1.72),(-2.72,-7.29,1.45),48,880,630)
        render('coop',(1.04,-4.24,.90),(2.31,-5.49,.4),41,860,620)
    else:sheet()

def backdrop():
    import palette as P
    nt=bpy.context.scene.world.node_tree
    n=nt.nodes;con=nt.links.new
    t=n.new('ShaderNodeTexCoord')
    ax=n.new('ShaderNodeSeparateXYZ')
    r=n.new('ShaderNodeMapRange')
    r.inputs[1].default_value=-.42;r.inputs[2].default_value=.38
    f=n.new('ShaderNodeValToRGB')
    ramp=f.color_ramp
    stops=[(0.,'a6c8cc'),(.395,'d9e5e2'),(.53,'f5ecda'),(.74,'bccdc9'),(1.,'93b8bb')]
    ramp.elements.remove(ramp.elements[1])
    for i,(pos,col) in enumerate(stops):
        el=ramp.elements.new(pos) if i else ramp.elements[0]
        el.color=(*P.linear(P.rgb(col)/255),1.)
    con(t.outputs['Normal'],ax.inputs[0]);con(ax.outputs[2],r.inputs[0]);con(r.outputs[0],f.inputs[0])
    con(f.outputs[0],n.get('Background').inputs[0])
def nameplate():
    # Typeset with the bundled Blender font. Render a monochrome mask for the proof sheet.
    empty();camera()
    sc=bpy.context.scene
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(0,0,0,1)
    txt=bpy.data.curves.new('Title',type='FONT');txt.body='hall0';txt.align_x='CENTER';txt.align_y='CENTER'
    txt.size=1.12;txt.space_character=1.05;txt.offset=.013
    ob=bpy.data.objects.new('Title',txt);sc.collection.objects.link(ob)
    m=bpy.data.materials.new('Label')
    if not m.node_tree:m.use_nodes=True
    em=m.node_tree.nodes.new('ShaderNodeEmission')
    m.node_tree.links.new(em.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    txt.materials.append(m)
    sc.cycles.samples=16
    render('title',(0,0,4),(0,0,0),w=512,h=196,ortho=3.22)
def sheet():
    import palette as P
    sc=bpy.context.scene
    sc.cycles.samples=8 if 'proof' in args else 36
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    sc.cycles.filter_width=1.37
    backdrop()
    render('hero',(.025,5.60,1.34),(0,-10,1.28),25,1600,1032)
    bg=sc.world.node_tree.nodes.get('Background').inputs[0]
    sc.world.node_tree.links.remove(bg.links[0])
    bg.default_value=(*P.linear(P.rgb('f0e9dc')/255),1)
    render('whole',(-19,-20,10),(0,-7.6,.78),w=1600,h=590,ortho=35)
    nameplate()
    a=P.loadimage(root/'tmp/hero.png')[:,:,:3]*255
    b=P.loadimage(root/'tmp/whole.png')[:,:,:3]*255
    text=P.loadimage(root/'tmp/title.png').reshape(49,4,128,4,4).mean(axis=(1,3))[:,:,0]
    b[-90:-41,66:194]=P.mix(b[-90:-41,66:194],'542e24',text)
    xx,yy=np.meshgrid(np.arange(64),np.arange(49))
    b[-90:-41,20:84]=P.mix(b[-90:-41,20:84],'bc632c',P.ink(P.star(xx-37,yy-23,17),1))
    P.saveimage(root/'out/sheet.png',np.vstack([b,a]),False)
if 'ref' not in args:build()
