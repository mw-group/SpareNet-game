"""Rebuild with node blender.mjs make.py. No assets required beyond refs/."""
from pathlib import Path
import sys, json, hashlib, struct, time
from collections import Counter
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
OUT=ROOT/'out'
TMP=ROOT/'tmp'
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
ATLAS=ROOT/'refs/chainset.jpg'
JPEG=ATLAS.read_bytes()
SHA=hashlib.sha256(JPEG).hexdigest()
ARGS=sys.argv[sys.argv.index('--')+1:]
START=time.monotonic()
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def export(ob,path):
    """Write evaluated corner attributes. Keep the studio JPEG entirely outside the codec."""
    mesh=ob.data
    mesh.calc_loop_triangles()
    uv=mesh.uv_layers.active.data
    verts={}
    indices=[]
    for tri in mesh.loop_triangles:
        for i in tri.loops:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            nx,ny,nz=mesh.corner_normals[i].vector
            u,v=uv[i].uv
            record=(x,z,-y,nx,nz,-ny,u,1.-v)
            indices.append(verts.setdefault(record,len(verts)))
    array=np.asarray(list(verts),'<f4')
    blob=bytearray()
    views=[]
    access=[]
    def view(raw,target=None):
        spec=dict(buffer=0,byteOffset=len(blob),byteLength=len(raw))
        if target: spec['target']=target
        views.append(spec)
        blob.extend(raw)
        blob.extend(b'\0'*(-len(blob)%4))
        return len(views)-1
    def acc(a,t):
        spec=dict(bufferView=view(a.tobytes(),34963 if t=='SCALAR' else 34962),
                  componentType=5123 if t=='SCALAR' else 5126,count=len(a),type=t)
        if len(access)==0: spec.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        access.append(spec)
        return len(access)-1
    attrs=dict(POSITION=acc(array[:,:3],'VEC3'),NORMAL=acc(array[:,3:6],'VEC3'),TEXCOORD_0=acc(array[:,6:],'VEC2'))
    prim=dict(attributes=attrs,indices=acc(np.array(indices,'<u2'),'SCALAR'),material=0,mode=4)
    gltf=dict(asset=dict(version="2.0",generator="Blender 5.1 / The Chain"),scene=0,
              scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],
              meshes=[dict(name='hard',primitives=[prim])],
              extensionsUsed=['KHR_materials_unlit'],
              materials=[dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
              textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
              images=[dict(name='chainset',bufferView=view(JPEG),mimeType='image/jpeg')],
              buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=access)
    data=json.dumps(gltf,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(data)+len(blob),len(data),0x4e4f534a)+data+
                     struct.pack('<2I',len(blob),0x004e4942)+blob)
def inspect(path):
    raw=path.read_bytes()
    _,ver,size,n,_=struct.unpack_from('<4s4I',raw)
    assert size==len(raw) and ver==2
    gltf=json.loads(raw[20:20+n])
    binary=raw[28+n:]
    def view(index):
        v=gltf['bufferViews'][index]
        return binary[v['byteOffset']:v['byteOffset']+v['byteLength']]
    def values(index):
        a=gltf['accessors'][index]
        return np.frombuffer(view(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    jpeg=view(gltf['images'][0]['bufferView'])
    assert jpeg==JPEG and hashlib.sha256(jpeg).hexdigest()==SHA
    assert len(gltf['meshes'])==len(gltf['materials'])==len(gltf['nodes'])==len(gltf['images'])==1
    assert gltf['meshes'][0]['name']=='hard' and gltf['materials'][0]['name']=='set' 
    p=gltf['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    pos,norm,uv=[values(p['attributes'][key]).astype(float) for key in ('POSITION','NORMAL','TEXCOORD_0')]
    idx=values(p['indices']).reshape(-1,3)
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
    flat,lut=np.unique(pos,axis=0,return_inverse=True)
    faces=lut.reshape(-1)[idx]
    edges=Counter((a,b) for f in faces for a,b in zip(f,np.roll(f,-1)))
    assert all(c==1 and edges[b,a]==1 for (a,b),c in edges.items())
    adj=[set() for _ in flat]
    for a,b in edges: adj[a].add(b)
    stack=[0]; included=set()
    while stack:
        v=stack.pop()
        if v not in included:
            included.add(v)
            stack.extend(adj[v]-included)
    assert len(included)==len(flat) and len(flat)*2==len(faces)
    tri=pos[idx]
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    dots=(normals*norm[idx].mean(axis=1)).sum(axis=1)
    assert np.min(dots)>1e-7, (np.argmin(dots),np.min(dots))
    assert np.sum(normals*tri[:,0])>0
    duv=1024*(uv[idx[:,1:]]-uv[idx[:,:1]])
    xyz=tri[:,1:]-tri[:,:1]
    sv=np.linalg.svd(np.linalg.solve(duv,xyz),compute_uv=False)
    stretch=sv[:,0]/sv[:,1]
    print(path.name,len(faces),'tris',len(flat),'positions',pos.min(0),pos.max(0),'1 shell. JPEG',hashlib.sha256(jpeg).hexdigest())
    print('  Max stretch %.3f at %d, %d over 1.5; min/max texels per m %.2f, %.2f'%(stretch.max(),stretch.argmax(),np.sum(stretch>1.5001),1/sv.max(),1/sv.min()))
    return tri,uv[idx]*1024,stretch
from curves import sculpt
files=['sw-oval','sw-round','sw-oval-far','sw-round-far']
if 'review' not in ARGS and 'sheet' not in ARGS and 'check' not in ARGS:
    references={}
    for name in files:
        reset()
        ref=references.get(name.removesuffix('-far'))
        ob=sculpt('oval' in name,name.endswith('-far'),ATLAS,ref)
        export(ob,OUT/(name+'.glb'))
        references[name]=inspect(OUT/(name+'.glb'))
    meshes=references
else:
    meshes={name:inspect(OUT/(name+'.glb')) for name in files}
import tests
tests.audit(meshes,"uv" in ARGS)
if 'debug' in ARGS:
    for n,(tri,uv,st) in meshes.items():
        for i in np.argsort(-st)[:3]:
            print(n, i,round(st[i],2),tri[i].round(3).tolist(),uv[i].round(1).tolist())
if 'build' not in ARGS and 'check' not in ARGS:
    import stage
    stage.present(ROOT,files,meshes,ARGS,SHA)
print('Runtime',round(time.monotonic()-START,3),'sec')
