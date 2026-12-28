"""Run node blender.mjs make.py for the full build.
Optional stages include refs, atlas, rebuild, check, sheet and distance.
The family previews wood/net/rock/coral use the current baked JPEG.
"""
import bpy,sys,os,math
import numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('ARGS',args,flush=True)
names=['log','logWide','net','netWide','rock','stack','coral']
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def load(asset,folder='refs'):
    bpy.ops.import_scene.gltf(filepath=str(base/folder/(asset+'.glb')))
    return [o for o in bpy.context.selected_objects if o.type=='MESH']
def emission(objs,refs=False):
    for o in objs:
        for m in o.data.materials:
            m.use_nodes=True
            n=m.node_tree.nodes
            links=m.node_tree.links
            if refs:
                v=n.new('ShaderNodeVertexColor')
                v.layer_name=o.data.color_attributes[0].name
            else:
                v=next(t for t in n if t.type=='TEX_IMAGE')
            e=n.new('ShaderNodeEmission')
            links.new(v.outputs[0],e.inputs[0])
            links.new(e.outputs[0],next(t for t in n if t.type=='OUTPUT_MATERIAL').inputs[0])
def draw(path,w,h,width,quality=3):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=quality
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(base/path)
    bpy.ops.object.camera_add(location=(0,0,2000))
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
    s.camera.data.clip_end=4000
    s.camera.data.ortho_scale=width*max(w,h)/w
    bpy.ops.render.render(write_still=True)
def place(objs,x,y,w,h,yaw,pitch):
    view=Matrix.Rotation(math.radians(pitch-90),4,'X')@Matrix.Rotation(math.radians(-yaw),4,'Z')
    p=np.array([view@o.matrix_world@v.co for o in objs for v in o.data.vertices])
    size=np.ptp(p,axis=0)
    c=(p.min(axis=0)+p.max(axis=0))/2
    sc=min(w/size[0],h/size[1])
    for o in objs:
        new=o.copy()
        bpy.context.collection.objects.link(new)
        new.matrix_world=Matrix.Translation((x,y,0))@Matrix.Scale(sc,4)@Matrix.Translation(-Vector(c))@view@o.matrix_world
    return size,sc
def references():
    clear()
    for i,n in enumerate(names):
        obs=load(n)
        for o in obs:
            p=np.array([o.matrix_world@v.co for v in o.data.vertices])
            print(n,o.name,len(p),p.min(0).round(4),p.max(0).round(4),np.ptp(p,0).round(4),o.data.color_attributes.keys())
        emission(obs,True)
        for j,(a,b) in enumerate([(0,10),(34,27),(145,3),(90,10)]):
            place(obs,(j-1.5)*4,(3-i)*2.4,3.85,2.23,a,b)
        for o in obs:o.hide_render=True
    draw('tmp/refs.png',1440,1512,16)
if 'refs' in args:references()
sys.path.insert(0,str(base))
import paint
from shoals import make_rock
import branches
if 'atlas' in args:
    clear()
    paint.bake()
from model import export
from timber import make_log
def build(n):
    clear()
    if n.startswith('log'):m=make_log('Wide' in n)
    elif n.startswith('net'):m=make_net('Wide' in n)
    else:m=make_rock(n)
    print(n,flush=True)
    export(n,m)
def test(assets,filename,views=None,w=500,h=360):
    clear()
    if views is None:views=[(0,7),(180,12),(35,29),(-65,8)]
    for i,n in enumerate(assets):
        obs=load(n,'out')
        emission(obs)
        for j,(a,b) in enumerate(views):
            place(obs,(j-(len(views)-1)/2)*w,((len(assets)-1)/2-i)*h,w*.95,h*.93,a,b)
        for o in obs:o.hide_render=True
    draw('tmp/'+filename+'.png',w*len(views),h*len(assets),w*len(views),5)
if 'wood' in args:
    for n in names[:2]:build(n)
    test(names[:2],'wood')
if 'woodlook' in args:test(['log','logWide'],'logs',[(148,22),(21,25),(-86,4)],640,410)
from fishery import make_net
if 'net' in args:
    for n in names[2:4]:build(n)
    test(names[2:4],'net',[(0,2),(162,19),(68,11)],630,620)
if 'rock' in args:
    for n in names[4:6]:build(n)
    test(names[4:6],'rock',[(0,12),(180,12),(46,22),(-125,17)],480,530)
if 'coral' in args:
    build('coral')
    test(['coral'],'coral',[(0,6),(180,15),(47,23),(-94,9)],460,500)
from inspect_glb import compare
if 'check' in args:compare()
if 'rebuild' in args:
    for n in names:build(n)
    compare()
from presentation import proof,distance
if 'sheet' in args:proof(clear,load,emission,place,draw)
if 'distance' in args:distance(names,clear,load,emission,place,draw)
if not args:
    clear()
    paint.bake()
    for n in names:build(n)
    compare()
    proof(clear,load,emission,place,draw)
    distance(names,clear,load,emission,place,draw)
def perspective():
    # Three development frames with a sea-level cut and a forward-looking camera.
    from presentation import material
    for i,layout in enumerate([
        [('log',1.42,4),('coral',-1.31,4.5),('net',-.46,9),('rock',3,9.2),('stack',-5.36,13),('logWide',.25,16),('netWide',1.1,30)],
        [('netWide',.22,6),('logWide',.3,12),('stack',6,14),('net',1.6,22),('coral',-5,24),('rock',-2.3,21),('log',-3.2,30)],
        [('rock',1.57,4.9),('net',-1.3,4.7),('coral',.5,8),('log',-2,11),('netWide',1,16),('stack',-6.3,23),('logWide',-1.1,30)]]):
        clear()
        for n,x,d in layout:
            obs=load(n,'out')
            emission(obs)
            for o in obs:o.location=(x,-d,0)
        s=bpy.context.scene
        bpy.ops.mesh.primitive_plane_add(size=130,location=(0,-12,-.004))
        bpy.context.object.data.materials.append(material('sea',[53,123,132]))
        bpy.ops.mesh.primitive_plane_add(size=110,location=(0,-50,0),rotation=(math.pi/2,0,0))
        bpy.context.object.data.materials.append(material('sky',[249,220,192]))
        bpy.ops.object.camera_add(location=(0,0,2.14))
        cam=s.camera=bpy.context.object
        cam.rotation_euler=Vector((0,-1,-.184)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=24
        s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=0;s.cycles.use_denoising=False
        s.view_settings.view_transform='Standard'
        s.render.resolution_x=1024;s.render.resolution_y=550;s.render.resolution_percentage=100
        s.render.filepath=str(base/'tmp'/f'scale{i}.png')
        bpy.ops.render.render(write_still=True)
if 'scale' in args:perspective()
