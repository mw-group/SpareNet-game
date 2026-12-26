"""The proof and presentation scenes only have access to the shipping GLBs."""
import json,struct,math,os,time
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix
from math import cos,sin,pi,radians
from functools import lru_cache
from layout import uv
root=Path(__file__).resolve().parent
@lru_cache(None)
def read(name):
    data=(root/'out'/('sw-'+name+'.glb')).read_bytes()
    l=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+l])
    blob=memoryview(data)[28+l:]
    def view(i):
        s=g['bufferViews'][i]
        return blob[s['byteOffset']:s['byteOffset']+s['byteLength']]
    prim=g['meshes'][0]['primitives'][0]
    def access(i,k):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(-1,k)
    p=access(prim['attributes']['POSITION'],3).astype(float)[:,[0,2,1]]
    p[:,1]*=-1
    v=access(prim['attributes']['TEXCOORD_0'],2).copy()
    v[:,1]=1-v[:,1]
    t=access(prim['indices'],3).astype(int)
    photo=bytes(view(g['images'][0]['bufferView']))
    assert photo==atlas
    return p,t,v[t].reshape(-1,2)
def emission(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    def node(key):return tree.nodes.new('ShaderNode'+key)
    link=tree.links.new
    target=node("OutputMaterial")
    em=node('Emission')
    tx=node('TexImage')
    tx.image=texture
    tx.interpolation='Linear'
    link(tx.outputs[0],em.inputs[0]);link(em.outputs[0],target.inputs[0])
    return mat,node,link,tx.outputs[0],em
def obj(name,p,t,tx,mat=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in p],[],[tuple(x) for x in t])
    me.materials.append(mat or paint)
    layer=me.uv_layers.new()
    layer.data.foreach_set('uv',np.asarray(tx,dtype=np.float32).flatten())
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    return ob
def init(w,h,samples=4):
    global camera,scene,texture,paint,atlas
    # Load the embedded texture, not the working copy.
    data=(root/'out/sw-shaft.glb').read_bytes()
    l=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+l]);v=g['bufferViews'][g['images'][0]['bufferView']]
    a=28+l+v['byteOffset']
    atlas=data[a:a+v['byteLength']]
    (root/'tmp/reloaded.jpg').write_bytes(atlas)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.dither_intensity=.5
    scene.render.filter_size=1.1
    scene.render.image_settings.compression=15
    camera=bpy.data.objects.new('Proof',bpy.data.cameras.new('Lens'))
    bpy.context.collection.objects.link(camera)
    camera.location=(0,-2000,0)
    camera.rotation_euler=(pi/2,0,0)
    scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=max(w,h);camera.data.clip_end=5500
    texture=bpy.data.images.load(str(root/'tmp/reloaded.jpg'))
    paint=emission('Flat')[0]
def shoot(fname):
    scene.render.filepath=str(root/'tmp'/(fname+'.png'))
    bpy.ops.render.render(write_still=True)
def sample(name,x,y,w,h,az,el,base=None,roll=0):
    p,t,v=read(name)
    # front faces the camera at zero yaw
    R=np.array(Matrix.Rotation(radians(roll),3,'Y')@Matrix.Rotation(radians(el),3,'X')@Matrix.Rotation(radians(-az),3,'Z'))
    p=p@R.T
    d=np.ptp(p,axis=0)
    p=(p-(p.max(axis=0)+p.min(axis=0))/2)*min(w/max(d[0],.0001),h/d[2])
    p[:,0]+=x-scene.render.resolution_x*.5
    p[:,2]+=scene.render.resolution_y*.5-y
    obj(name,p,t,v)
def proof(names):
    init(1440,300*len(names),3)
    for i,name in enumerate(names):
        for j,(az,el) in enumerate([(0,0),(88,12),(-34,20),(148,-17),(23,16),(-38,20)]):
            if name in ['hollow','table-level']:el=[67,14,40,-24,48,28][j]
            if 'nought' in name or 'shaft' in name:az=[0,76,27,-40,8,35][j]
            sample(name+('-far' if j>=4 else ''),120+j*240,150+300*i,219,268,az,el)
    shoot('proof')
def cells():
    boxes=[];y=0
    for far in [False,True]:
        for names,H in [
            ([('shaft',580),('shaft-b',580),('slit',440)],456),
            ([('frame',832),('needle',270),('needle-tip',242),('cord',256)],474),
            ([('prop',800),('hollow',800)],302),
            ([('nought',335),('nought-new',410),('table-level',855)],390)]:
            h=H if not far else round(H*.76)
            x=0
            for name,w in names:
                boxes.append((name+('-far' if far else ''),x,y,w,h))
                x+=w
            y+=h
    return boxes,y
def index():
    layout,H=cells()
    (root/'tmp/labels.json').write_text(json.dumps(layout))
    init(1600,H,12)
    for name,x,y,w,h in layout:
        base=name.removesuffix('-far')
        views={'shaft':[(0,0),(-40,14)],'shaft-b':[(0,0),(39,14)],
            'slit':[(-11,6),(44,13)],'hollow':[(5,66),(136,26)],
            'frame':[(0,3),(146,14)],'needle':[(10,5),(-144,10)],
            'needle-tip':[(0,1),(-148,8)],'cord':[(0,0),(-160,5)],
            'prop':[(-23,22,-17),(154,27,-15)],'nought':[(0,0),(-44,11)],
            'nought-new':[(0,6),(35,15)],'table-level':[(-23,33),(148,27)]}
        for j,v in enumerate(views[base]):
            sample(name,x+w*(.265+.47*j),y+(h-38)*.5+6,w*.446,h-71,*v[:2],roll=v[2] if len(v)>2 else 0)
    shoot('index')
def distance():
    init(1440,618,6)
    for k,name in enumerate(['shaft','shaft-b','slit','needle','needle-tip','hollow','frame','cord','prop','nought','nought-new','table-level']):
        for j in range(2):
            nm=name+('-far' if j else '')
            p,t,v=read(nm)
            el=radians(15 if name!='hollow' else 40)
            R=np.array(Matrix.Rotation(el,3,'X')@Matrix.Rotation(.47,3,'Z'))
            p=p@R.T
            p=(p-(p.max(axis=0)+p.min(axis=0))/2)*22.
            p[:,0]+=120+240*(k%6)-720+(2*j-1)*56
            p[:,2]+=144-(k//6)*290
            obj(nm,p,t,v)
    shoot('distance')
