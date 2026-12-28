"""Blotter desk set. Run with node blender.mjs make.py to rebuild, render and check.
Pass -- refs, -- turn, -- inspect, -- far or -- verify for isolated reviews.
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
from math import radians as rad
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--'] or ['all','sheet','report']
for path in ('out','tmp'):os.makedirs(path,exist_ok=True)
names='bookpile bookrow globe calc keyboard phone notes notes2 envelope'.split()

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def read(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),import_shading='FLAT')
    o=bpy.context.selected_objects[0]
    m=o.data.materials[0]
    m.use_nodes=True
    tree=m.node_tree
    inp=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface']
    em=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(em.outputs[0],inp)
    if o.data.color_attributes:
        src=tree.nodes.new('ShaderNodeVertexColor')
        src.layer_name=o.data.color_attributes[0].name
    else:
        src=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    tree.links.new(src.outputs[0],em.inputs[0])
    return o

def render(folder,filename,layout,cols,w,h,samples=2,alpha=False):
    clear()
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=alpha
    world=bpy.data.worlds.new('ground')
    s.world=world
    world.color=(.55,.58,.64)
    rows=math.ceil(len(layout)/cols)
    cam=bpy.data.cameras.new('Review')
    cam.type='ORTHO'
    cam.ortho_scale=max(cols,rows*h/w)*40
    co=bpy.data.objects.new('Review',cam)
    s.collection.objects.link(co)
    co.location=(0,-70,0);co.rotation_euler=(math.pi/2,0,0)
    cam.clip_end=200
    s.camera=co
    s.render.resolution_x=w*cols;s.render.resolution_y=h*rows;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.filepath=os.path.abspath(filename)
    objs={}
    for i,(n,yaw,pitch,fit) in enumerate(layout):
        if n not in objs:
            o=read(folder+'/'+n+'.glb')
            objs[n]=o
        else:
            o=objs[n].copy();s.collection.objects.link(o)
        rot=Matrix.Rotation(rad(pitch),4,'X')@Matrix.Rotation(rad(-yaw),4,'Z')
        v=[rot@v.co for v in o.data.vertices]
        mi=Vector(map(min,zip(*v)));ma=Vector(map(max,zip(*v)))
        size=ma-mi
        scale=40*fit*min(1/size.x,h/w/size.z)
        pos=Vector((40*(i%cols-(cols-1)/2),0,40*h/w*((rows-1)/2-i//cols)))
        o.matrix_world=Matrix.Translation(pos-(mi+ma)*scale*.5)@rot@Matrix.Scale(scale,4)
    bpy.ops.render.render(write_still=True)

if 'refs' in args:
    render('refs','tmp/old.png',[(n,a,b,.92) for n in names for a,b in [(30,44),(202,19)]],6,270,230,3)
def bounds(d):
    a=d['accessors'][0]
    return [(a['min'][0],a['max'][0]),(-a['max'][2],-a['min'][2]),(a['min'][1],a['max'][1])]
def meta(f):
    import json,struct
    b=open(f,'rb').read()
    return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
def build(seq):
    import form,bmesh
    for name in seq:
        clear()
        mat=bpy.data.materials.new('solid')
        if not mat.use_nodes:mat.use_nodes=True
        n=mat.node_tree
        tex=n.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(os.path.abspath('tmp/Desk.jpg'))
        b=next(k for k in n.nodes if k.type=='BSDF_PRINCIPLED')
        n.links.new(tex.outputs[0],b.inputs['Base Color'])
        shape=getattr(form,name)()
        o=shape.finish(name,mat,bounds(meta('refs/'+name+'.glb')))
        mesh=bmesh.new();mesh.from_mesh(o.data)
        print('EDGE',sum(not e.is_manifold for e in mesh.edges),sum(not e.is_contiguous for e in mesh.edges),min(e.calc_length() for e in mesh.edges))
        bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
        bmesh.ops.triangulate(mesh,faces=list(mesh.faces),quad_method='BEAUTY')
        print('TRI',len(mesh.faces),min(f.calc_area() for f in mesh.faces),sum(1 for f in mesh.faces if f.calc_area()<.00001))
        mesh.to_mesh(o.data);mesh.free()
        bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'),export_format='GLB',export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO',export_animations=False)

if 'books' in args:
    render('out','tmp/books.png',[(n,a,b,.90) for n in names[:3] for a,b in [(12,13),(-34,39),(147,25)]],3,480,400,4,True)
if 'all' in args:
    from paint import paint
    paint();build(names)
if 'inspect' in args:
    for q in [1,2]:
        render('out','tmp/review%d.png'%q,[(n,a,b,.93) for n in names[3*q:3*q+3] for a,b in [(0,75),(32,34),(-148,19)]],3,510,424,6,True)
if 'verify' in args:
    import validate
    for name in names:validate.check(name,True)
if 'turn' in args:
    render('out','tmp/turn.png',[(n,a,b,.9) for n in names for a,b in [(0,0),(90,6),(180,0),(270,8),(170,-40)]],5,288,165,4,True)
if 'sheet' in args:
    import sheet,subprocess
    sheet.arrange(read,clear)
    subprocess.run(['python3','sheet.py'],check=True)
if 'far' in args:
    import subprocess
    for i,n in enumerate(names):
        clear()
        s=bpy.context.scene
        s.render.engine='CYCLES';s.cycles.samples=6
        s.cycles.use_denoising=False;s.cycles.max_bounces=0
        s.view_settings.view_transform='Standard';s.render.film_transparent=True
        ob=read('out/'+n+'.glb')
        v=[v.co for v in ob.data.vertices]
        center=.5*(Vector(map(min,zip(*v)))+Vector(map(max,zip(*v))))
        cam=bpy.data.cameras.new('80 metres')
        co=bpy.data.objects.new('80 metres',cam);s.collection.objects.link(co);s.camera=co
        cam.lens=40;cam.clip_end=200
        co.location=center+Vector((.26,-1,.215)).normalized()*80
        co.rotation_euler=(center-co.location).to_track_quat('-Z','Y').to_euler()
        s.render.resolution_percentage=100;s.render.resolution_x=720;s.render.resolution_y=480
        s.render.filepath=os.path.abspath('tmp/80m%d.png'%i)
        bpy.ops.render.render(write_still=True)
    subprocess.run(['python3','-c',"""from PIL import Image
all=Image.new('RGB',(1536,1080),'#2c4354')
for i in range(9):
    img=Image.open('tmp/80m%d.png'%i).crop((104,60,616,420))
    all.paste(img,(512*(i%3),360*(i//3)),img)
all.save('tmp/far.png')"""],check=True)

if 'report' in args:
    import validate
    validate.report()
