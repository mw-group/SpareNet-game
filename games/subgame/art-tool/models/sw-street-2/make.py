"""Rebuild with node blender.mjs make.py stage catalog then python3 -B proof.py.
Without flags the builder exports just the models. Use proof for a turntable."""
from pathlib import Path
import sys,os,struct,json,math
from math import cos,sin,pi,sqrt
from collections import Counter,defaultdict
import numpy as np
import bpy,bmesh
from mathutils import Vector
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ("tmp","out"):Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
import forms
tex=Path('refs/lane.jpg').read_bytes()
def dump(name,model,limit):
    mesh=bpy.data.meshes.new('hard')
    pts=list(dict.fromkeys(v for f,uv in model.faces for v in f))
    key={v:i for i,v in enumerate(pts)}
    mesh.from_pydata(pts,[],[[key[v] for v in f] for f,uv in model.faces])
    assert not mesh.validate(),name
    uv=mesh.uv_layers.new(name='UVMap')
    for i,(u,v) in enumerate(x for f,t in model.faces for x in t):
        uv.data[i].uv=(u/1024,1-v/1024)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if name=="chute-far" and sum(f.calc_area()*f.normal.z for f in bm.faces)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    corners,indices={},[]
    a=np.asarray(pts)
    def y_up(v):
        return (v[0],v[2],-v[1])
    for tri in mesh.loop_triangles:
        if tri.area<1.e-9:print('zero',name,[pts[j] for j in tri.vertices])
        for i in tri.loops:
            loop=mesh.loops[i]
            u,v=mesh.uv_layers.active.data[i].uv
            normal=mesh.polygons[tri.polygon_index].normal
            k=(*y_up(mesh.vertices[loop.vertex_index].co),*y_up(normal),u,1-v)
            indices.append(corners.setdefault(k,len(corners)))
    n=len(indices)//3
    print(name, n, '/', limit, np.round(a.min(0),3),np.round(a.max(0),3),flush=True)
    assert n<=limit
    # Write directly from Blender loop data so the supplied JPEG is byte identical.
    buf=bytearray()
    views=[]; access=[]
    def add(data,target=None):
        idx=len(views)
        views.append(dict(buffer=0,byteLength=len(data),byteOffset=len(buf)))
        if target:views[-1]['target']=target
        buf.extend(data);buf.extend(b'\0'*(-len(buf)%4))
        return idx
    data=np.asarray(list(corners),dtype='<f4')
    for start,width in [(0,3),(3,3),(6,2)]:
        q=data[:,start:start+width]
        access.append(dict(bufferView=add(q.tobytes(),34962),count=len(q),componentType=5126,type='VEC'+str(width),min=q.min(0).tolist(),max=q.max(0).tolist()))
    access.append(dict(bufferView=add(np.asarray(indices,dtype='<u2').tobytes(),34963),count=len(indices),componentType=5123,type='SCALAR'))
    img=add(tex)
    doc=dict(asset={'version':'2.0','generator':'Morning Scale Street / Blender '+bpy.app.version_string},scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],
      buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=access,
      meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
      images=[dict(bufferView=img,mimeType='image/jpeg',name='lane')],textures=[dict(source=0,sampler=0)],samplers=[dict(minFilter=9987,magFilter=9729)],
      extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='set',doubleSided=(name=="chute-far"),extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))])
    head=json.dumps(doc,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    Path('out/sw-'+name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(head)+len(buf)+28,len(head),0x4e4f534a)+head+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    bpy.data.meshes.remove(mesh)
bpy.ops.wm.read_factory_settings(use_empty=True)
for name,(op,n,f) in forms.models.items():
    for lod in [False,True]:
        dump(name+('-far' if lod else ''),op(lod),f if lod else n)
if 'proof' in sys.argv:
    exec(Path('turn.py').read_text())
if 'stage' in sys.argv or 'catalog' in sys.argv or 'detail' in sys.argv:
    import plate
    if 'stage' in sys.argv:
        plate.court()
        plate.market()
        plate.shop()
    if 'catalog' in sys.argv:
        plate.parts(False)
        plate.parts(True)
        plate.distance()
    if 'detail' in sys.argv:plate.shop()
