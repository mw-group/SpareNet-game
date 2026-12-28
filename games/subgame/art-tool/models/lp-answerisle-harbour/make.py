import bpy, numpy as np, os,sys,math
from pathlib import Path
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
(root/'tmp').mkdir(exist_ok=True)
(root/'out').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names='ferry bibiboat rowboat buoy pier0 pier1 bridge'.split()
limits=[1660,690,330,230,1070,3000,2670]
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def unpack(folder,name):
    bpy.ops.import_scene.gltf(filepath=str(root/folder/(name+'.glb')))
    ob=[o for o in bpy.context.selected_objects if o.type=='MESH']
    for o in ob:
        m=o.data
        mat=m.materials[0]
        mat.use_nodes=True
        nt=mat.node_tree
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        tex=nt.nodes.new('ShaderNodeVertexColor') if folder=='refs' else next(n for n in nt.nodes if n.type=='TEX_IMAGE')
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tex.outputs[0],em.inputs[0])
        nt.links.new(em.outputs[0],out.inputs[0])
    return ob
def setup(w,h,path,scale,samples=3):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=str(root/path)
    scene.view_settings.view_transform='Standard'
    c=bpy.data.cameras.new('proof')
    c.type='ORTHO'
    c.ortho_scale=scale
    co=bpy.data.objects.new('proof',c)
    scene.collection.objects.link(co)
    co.location=(0,0,50)
    scene.camera=co
def place(group,az,el,x,y,w,h,zoom=None):
    a,e=np.radians([az,el])
    mat=Matrix.Rotation(e-math.pi/2,4,'X') @ Matrix.Rotation(-a,4,'Z')
    pts=np.array([mat@o.matrix_world@v.co for o in group for v in o.data.vertices])
    lo,hi=pts.min(0),pts.max(0)
    s=zoom or min(w/(hi-lo)[0],h/(hi-lo)[1])
    transform=Matrix.Translation((x,y,0))@ Matrix.Scale(s,4)@Matrix.Translation(-(lo+hi)/2)@mat
    for o in group:
        p=o.copy()
        bpy.context.scene.collection.objects.link(p)
        p.matrix_world=transform@o.matrix_world
    return s
def proof(folder):
    clean()
    setup(1800,1820,'tmp/'+folder+'.png',18.2)
    for i,name in enumerate(names):
        group=unpack(folder,name)
        views=[(0,8),(90,8),(146,32),(-38,36)] if i<4 else [(0,25),(155,35)] if i==6 else [(90,23),(-65,50)]
        for j,(a,e) in enumerate(views):
            step=18/len(views)
            place(group,a,e,-9+(j+.5)*step,7.8-i*2.6,step-.25,2.39)
        for o in group: bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.render.render(write_still=True)
if 'refs' in args or not args:proof('refs')
if 'refs' not in args:
    import output
    if 'fast' not in args:output.bake()
    chosen=[name for name in names if name in args] or names
    for name in chosen:output.build(name,limits[names.index(name)])
    names=chosen
    proof('out')
def showcase(folder,name):
    clean()
    setup(1800,1330,'tmp/'+name+'-big.png',18,9)
    group=unpack(folder,name)
    for j,(a,e) in enumerate([(-38,29),(140,44),(88,8),(8,59)]):
        place(group,a,e,-4.5+(j%2)*9,3.325-(j//2)*6.65,8.78,6.37)
    for o in group:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.render.render(write_still=True)
if 'big' in args:
    for name in chosen:showcase('out',name)
if 'check' in args:
    import audit
    for name in chosen:audit.inspect(name)
if 'sheet' in args or not args:
    import folio
    folio.folio(clean,setup,place,unpack,28)
    folio.distant(clean,setup,place,unpack,names)

if not args:
    import audit
    audit.notes(names,limits)
def elevations():
    clean()
    setup(1800,1750,'tmp/elevations.png',18,7)
    for i,name in enumerate(names):
        group=unpack('out',name)
        for j,angle in enumerate([0,90,180,-90]):
            place(group,angle,3,-6.75+j*4.5,7.5-i*2.5,4.32,2.25)
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.render.render(write_still=True)
if not args:elevations()
