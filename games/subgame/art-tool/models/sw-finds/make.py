"""Run in Blender via node blender.mjs make.py [review | sheet | export].
The default builds all twelve assets and their proof sheet from refs/parts.jpg."""
from pathlib import Path
import sys,os,json,time,hashlib,struct
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
import bpy
import numpy as np
from forms import build,v,pi,cos,sin,radians,unit,cyc
from mathutils import Vector,Matrix
start=time.time()
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('RUN',mode,root,flush=True)
mode=mode[0] if mode else 'all'
temp=root/'tmp';out=root/'out'
for path in [temp,out]:path.mkdir(exist_ok=True)
atlas=root/'refs/parts.jpg'
jpeg=atlas.read_bytes()
digest=hashlib.sha256(jpeg).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=4
scene.cycles.max_bounces=0
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.dither_intensity=0
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Ground')
def rgb(h):
    a=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
    return tuple(np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4))
scene.world.color=rgb('e5e0d6')
img=bpy.data.images.load(str(atlas))
def material(name,col=None):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes;n.clear()
    L=mat.node_tree.links
    em=n.new('ShaderNodeEmission')
    if col:
        em.inputs[0].default_value=(*rgb(col),1)
    else:
        pic=n.new('ShaderNodeTexImage');pic.image=img
        L.new(pic.outputs[0],em.inputs[0])
    L.new(em.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
    return mat
surface=material('set')
def mesh(pts,tri,uv,mat,name='hard'):
    data=bpy.data.meshes.new(name)
    data.from_pydata([tuple(x) for x in pts],[],tri)
    data.materials.append(mat)
    if uv is not None:
        mapping=data.uv_layers.new(name='UVMap')
        coords=np.array(uv,dtype='f')/1024
        coords[:,:,1]=1-coords[:,:,1]
        mapping.data.foreach_set('uv',coords.ravel())
    data.update()
    return data
def place(data,name='hard'):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    return ob
def clear():
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
def camera(w,h):
    cam=bpy.data.cameras.new('Proof')
    ob=place(cam,'camera')
    cam.clip_end=10000
    scene.camera=ob
    scene.render.resolution_x=w;scene.render.resolution_y=h
    return ob
def render(path,samples=4):
    scene.cycles.samples=samples
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    print('saved',path,round(time.time()-start,2),flush=True)

def show(m,x,y,w,h,az,el,scl=1):
    a,e=radians(az),radians(el)
    eye=v(sin(a)*cos(e),-cos(a)*cos(e),sin(e))
    right=v(cos(a),sin(a),0)
    R=np.stack([right,np.cross(eye,right),eye])
    p=m.pts@R.T
    width,height=np.ptp(p,axis=0)[:2]
    sc=min(w/width,h/height)*scl
    center=(p.max(0)+p.min(0))/2
    obj=place(m.mesh)
    obj.rotation_euler=Matrix(R.tolist()).to_euler()
    obj.scale=(sc,sc,sc)
    obj.location=v(x,y,0)-center*sc
def review():
    clear()
    w,h=2040,1960
    cam=camera(w,h)
    cam.data.type='ORTHO';cam.data.ortho_scale=w;cam.location.z=2000
    for i,m in enumerate(models[:6]):
        for j,(a,e) in enumerate([(-24,30),(150,30),(0,4),(90,10),(180,8),(7,76),(-20,26)]):
            show(models[i+6] if j==6 else m,-850+340*i,840-j*280,306,244,a,e)
    render(temp/'review.png',4)

def export(m):
    # Serialize the evaluated Blender triangles verbatim. One indexed primitive
    # per model. Unmodified bytes are appended as their own glTF bufferView.
    me=m.mesh
    points=[];normals=[];uvs=[];indices=[];lookup={}
    def yup(p):return (p.x,p.z,-p.y)
    for f in me.polygons:
        n=yup(f.normal)
        for loop in f.loop_indices:
            index=me.loops[loop].vertex_index
            u,v0=me.uv_layers.active.data[loop].uv;uv=(u,1-v0)  # glTF counts v from the top
            key=(index,uv,n)
            if key not in lookup:
                lookup[key]=len(points)
                points.append(yup(me.vertices[index].co));uvs.append(uv);normals.append(n)
            indices.append(lookup[key])
    views=[];acc=[];blob=bytearray()
    def block(chunk,target=None):
        view=dict(buffer=0,byteOffset=len(blob),byteLength=len(chunk))
        if target:view['target']=target
        views.append(view);blob.extend(chunk);blob.extend(bytes(-len(blob)%4))
        return len(views)-1
    def attr(a,fmt='VEC3',idx=False,ext=False):
        b=np.asarray(a,dtype='<u2' if idx else '<f4')
        i=block(b.tobytes(),34963 if idx else 34962)
        rec=dict(bufferView=i,componentType=5123 if idx else 5126,count=len(b),type=fmt)
        if ext:rec.update(min=b.min(0).tolist(),max=b.max(0).tolist())
        acc.append(rec)
        return len(acc)-1
    prim=dict(attributes={'POSITION':attr(points,ext=True),'NORMAL':attr(normals),'TEXCOORD_0':attr(uvs,'VEC2')},
              indices=attr(indices,'SCALAR',True),material=0)
    im=block(jpeg)
    doc=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Finds'),
        extensionsUsed=['KHR_materials_unlit'],
        scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[prim])],
        materials=[dict(name='set',doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0)))],
        textures=[dict(source=0)],images=[dict(name='parts',mimeType='image/jpeg',bufferView=im)],
        accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))])
    head=json.dumps(doc,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,len(head)+len(blob)+28,len(head),b'JSON')+head+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    path=out/(m.name+'.glb')
    path.write_bytes(data)
    data=path.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    view=doc['bufferViews'][doc['images'][0]['bufferView']]
    off=28+size+view['byteOffset']
    assert data[off:off+view['byteLength']]==jpeg
    print(path.name,digest)
models=build()
for m in models:
    assert len(m.tri)<=m.cap and m.sv.min()>=100 and m.sv.max()<=300
    m.mesh=mesh(m.pts,m.tri,m.uv,surface)
if mode in ('all','export'):
    for m in models:export(m)
    from audit import audit
    audit()
if mode=='review':review()
if mode in ('all','sheet','distance'):
    exec((root/'proof.py').read_text())
print('completed in',round(time.time()-start,2),flush=True)
