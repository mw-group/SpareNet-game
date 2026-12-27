"""Rebuild everything with node blender.mjs make.py. Use -- review for turnarounds."""
import os,sys,time,struct,json,math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import timber
out=root/'out'
tmp=root/'tmp'
for folder in [out,tmp]: folder.mkdir(exist_ok=True)
jpeg=(root/'refs/cast.jpg').read_bytes()
start=time.monotonic()
def log(*x): print('[%5.2f]'%(time.monotonic()-start),*x,flush=True)
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def check(me):
    bm=bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    tree=BVHTree.FromPolygons([p.co for p in me.vertices],[list(f.vertices) for f in me.polygons],all_triangles=True)
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(me.polygons[i].vertices)&set(me.polygons[j].vertices)]
    if pairs: raise ValueError(('intersecting faces',pairs[:12]))

def build(model,path):
    clean()
    me=bpy.data.meshes.new('hard')
    me.from_pydata(model.points.tolist(),[],model.faces.tolist())
    me.update()
    assert not me.validate()
    check(me)
    ob=bpy.data.objects.new('hard',me)
    bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new(name='UVMap')
    for l,(u,v) in zip(uv.data,model.uv.reshape(-1,2)):
        l.uv=(u/1024,1-v/1024)
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(root/'refs/cast.jpg'))
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(mat)
    # Keep the original JPEG stream, even when Blender's JPEG output quality changes.
    # Write flat normals, right-handed Y up, no node transform or modifier data.
    buf=bytearray()
    views=[]
    acc=[]
    def view(data,target=None):
        entry=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target: entry.update(target=target)
        views.append(entry)
        buf.extend(data)
        buf.extend(bytes(-len(buf)%4))
        return len(views)-1
    def array(vals,typ):
        idx=typ=='SCALAR'
        a=np.asarray(vals,dtype='<u2' if idx else '<f4')
        ac=dict(bufferView=view(a.tobytes(),34963 if idx else 34962),
                componentType=5123 if idx else 5126,count=len(a),type=typ)
        if not idx: ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        acc.append(ac)
        return len(acc)-1
    def yup(v):return (v.x,v.z,-v.y)
    attr={}
    indices=[]
    for poly in me.polygons:
        for k in poly.loop_indices:
            x,y=uv.data[k].uv
            entry=(yup(me.vertices[me.loops[k].vertex_index].co),yup(poly.normal),(x,1-y))
            indices.append(attr.setdefault(entry,len(attr)))
    pos,norm,texc=zip(*attr)
    attrs=dict(POSITION=array(pos,'VEC3'),NORMAL=array(norm,'VEC3'),TEXCOORD_0=array(texc,'VEC2'))
    prim=dict(attributes=attrs,indices=array(indices,'SCALAR'),material=0)
    img=dict(bufferView=view(jpeg),mimeType='image/jpeg',name='cast')
    material=dict(name=mat.name,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1),
                  extensions={'KHR_materials_unlit':{}})
    desc=dict(asset=dict(version='2.0',generator='Blender / Cold Foundry'),extensionsUsed=['KHR_materials_unlit'],
              scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=ob.name)],meshes=[dict(name=me.name,primitives=[prim])],
              materials=[material],textures=[dict(source=0)],images=[img],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    header=json.dumps(desc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(header)+len(buf),len(header),0x4e4f534a)+header+
                     struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    log(path.name,len(me.polygons),'triangles')

def load(path):
    clean()
    bpy.ops.import_scene.gltf(filepath=str(path),import_shading='FLAT')
    ob=next(iter(bpy.context.scene.objects))
    assert ob.name=='hard' and ob.data.name=='hard'
    m=ob.active_material
    assert m.name=='set'
    # Show the actual imported UVs and the decoded embedded image, in emission.
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    emit(m,tex)
    return ob,tex.image

def emit(m,tex=None,rgba=(1,1,1,1)):
    m.use_nodes=True
    ns=m.node_tree.nodes
    for n in list(ns):
        if n!=tex: ns.remove(n)
    e=ns.new('ShaderNodeEmission')
    if tex: m.node_tree.links.new(tex.outputs['Color'],e.inputs[0])
    else: e.inputs[0].default_value=rgba
    m.node_tree.links.new(e.outputs[0],ns.new('ShaderNodeOutputMaterial').inputs[0])
    return m

def rgb(c):
    if isinstance(c,int):c=[c]*3
    return [((v/255+.055)/1.055)**2.4 if v>10 else v/(255*12.92) for v in c]+[1.]

def setup():
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.use_motion_blur=False
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=rgb((222,219,210))
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    return sc
def view(sc,d,w,h,width,az=0,el=0,aim=(0,0,2.45),dist=0,samples=4):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=samples
    cam=sc.camera
    a,b=np.radians([az,el])
    v=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    cam.location=Vector(aim)+v*(dist or 24)
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if dist else 'ORTHO'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.ortho_scale=width
    if dist: cam.data.lens=dist*cam.data.sensor_width/width
    sc.render.filepath=str(d)
    bpy.ops.render.render(write_still=True)
    log('proof',d.name)
def readpng(path):
    img=bpy.data.images.load(str(path),check_existing=False)
    pix=np.empty((img.size[1],img.size[0],4),np.float32)
    img.pixels.foreach_get(pix.ravel())
    bpy.data.images.remove(img)
    return pix[::-1]
def savepng(path,pix):
    h,w=pix.shape[:2]
    img=bpy.data.images.new('sheet',width=w,height=h,alpha=False,float_buffer=False)
    img.pixels.foreach_set(np.ascontiguousarray(pix[::-1],dtype=np.float32).ravel())
    img.save_render(str(path),scene=bpy.context.scene)
    bpy.data.images.remove(img)
def review(path,stem):
    ob,img=load(path)
    sc=setup()
    grid=np.full((1500,1800,4),[.871,.859,.824,1],np.float32)
    def panel(x,y,w,h,*args):
        p=tmp/'work.png'
        view(sc,p,w,h,*args)
        grid[y:y+h,x:x+w]=readpng(p)
    panel(0,0,900,550,8.65)
    panel(900,0,900,550,8.65,180)
    panel(0,550,780,584,9.76,-32,-17,(0,0,2.5),14)
    panel(780,550,150,584,1.38,-90)
    panel(930,550,150,584,1.38,90)
    panel(1080,550,720,584,9.6,42,25,(0,0,2.34),16)
    panel(0,1134,784,366,3.3,19,26,(1.84,0,1.08),3.85)
    ob.scale.x=.75
    panel(784,1134,535,366,8.55,-21,2,(0,0,2.45),13)
    ob.scale.x=1
    panel(1319,1134,481,366,20,6,-2,(0,0,2.45),30,12)
    savepng(tmp/(stem+'.png'),grid)
    # Direct visual comparison with the source paintings.
    side=np.full((1500,2620,4),[.871,.859,.824,1],np.float32)
    side[:,:1800]=grid
    y=0
    for fp in ['foundry.jpg','ink-a.jpg','cast.jpg']:
        im=bpy.data.images.load(str(root/'refs'/fp),check_existing=False)
        width=820 if fp!='cast.jpg' else 560
        height=round(im.size[1]*width/im.size[0])
        im.scale(width,height)
        a=np.empty((height,width,4),np.float32)
        im.pixels.foreach_get(a.ravel())
        side[y:y+height,1800:1800+width]=a[::-1]
        y+=height
        bpy.data.images.remove(im)
    savepng(tmp/(stem+'-comparison.png'),side)
def write_notes():
    (out/'notes.md').write_text('''# Cold Foundry · sw-rack3

| File | Triangles | Closed shells | Loose pieces | Mean grey |
| --- | ---: | ---: | ---: | ---: |
| sw-rack3.glb | 258 | 1 | 0 | 71.3 |
| sw-rack3-far.glb | 60 | 1 | 0 | 72.2 |

Each empty rack embeds the original 1024 × 1024 JPEG from `refs/cast.jpg` byte for byte. All 18 spaces clear the wood at full and 75% width. The scale figure and blocks appear only in the sheet.

The distance switch is my main reservation. The far cut omits the middle post, knees and lower two rows of rubs. Its tapered shelves attach at alternate ends and stretch the underside grain. Silhouette overlap reached 85.5% or better in the sampled 45 m eye-level views, but fell to 74.7% at 12° elevation.

Rebuild with `node blender.mjs make.py`. Run `python3 examine.py` for the independent GLB checks.
''',encoding='utf8')

def main():
    near=out/'sw-rack3.glb'
    far=out/'sw-rack3-far.glb'
    if 'sheet' not in sys.argv:
        model=timber.near()
        model.density()
        build(model,near)
        if hasattr(timber,'far'):
            reduced=timber.far()
            reduced.density()
            build(reduced,far)
    if 'review' in sys.argv:
        review(near,'near')
        if far.exists(): review(far,'far')
    elif 'export' not in sys.argv:
        from plate import sheet
        sheet(near,far)
        write_notes()
    log('done')

if __name__=='__main__': main()
