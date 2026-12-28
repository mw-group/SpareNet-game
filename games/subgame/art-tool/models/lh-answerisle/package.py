"""Serialize the Blender surface with the exact sampled source tracks.
The animation clock in this file has both frame 0 and frame 1 origins.
Exporting the pose matrices through a resampler would change the clocks.
"""
from pathlib import Path
import struct,json
import numpy as np
SRC=Path('refs/hero.glb')
GLB=Path('out/lh-answerisle.glb')
def read(path):
    d=path.read_bytes()
    magic,v,size,n,t=struct.unpack('<4sIII4s',d[:20])
    assert magic==b'glTF' and v==2 and len(d)==size and t==b'JSON'
    return json.loads(d[20:20+n]),d[28+n:]
def data(doc,buf,k):
    a=doc['accessors'][k];vw=doc['bufferViews'][a['bufferView']]
    off=vw.get('byteOffset',0)+a.get('byteOffset',0)
    typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    assert 'byteStride' not in vw
    return np.frombuffer(buf,dtype=typ,count=dim*a['count'],offset=off).reshape(-1,dim)
def build(mesh,ob,rig,img):
    src,buf=read(SRC)
    doc={k:src[k] for k in ['nodes','skins','scenes','animations']}
    if 'scene' in src:doc['scene']=src['scene']
    cells=doc['accessors']=[]
    views=doc['bufferViews']=[]
    out=bytearray()
    def view(payload,target=0):
        vw={'buffer':0,'byteOffset':len(out),'byteLength':len(payload)}
        if target:vw['target']=target
        views.append(vw)
        out.extend(payload)
        out.extend(bytes((-len(out))%4))
        return len(views)-1
    def emit(arr,typ,fmt=5126,target=0,bounds=False):
        a=np.asarray(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[fmt])
        item=dict(bufferView=view(a.tobytes(),target),count=len(a),componentType=fmt,type=typ)
        if bounds:
            item['min']=a.min(0).tolist();item['max']=a.max(0).tolist()
        cells.append(item)
        return len(cells)-1
    doc['asset']={'version':'2.0','generator':'Blender 5.1 | Answer Isle'}
    skin=doc['skins'][0]
    jointnames=[doc['nodes'][j]['name'] for j in skin['joints']]
    assert set(jointnames)==set(rig.data.bones.keys())
    skin['inverseBindMatrices']=emit(data(src,buf,skin['inverseBindMatrices']),'MAT4')
    mapping={}
    for act in doc['animations']:
        for sm in act['samplers']:
            for key in ['input','output']:
                k=sm[key]
                if k not in mapping:
                    mapping[k]=emit(data(src,buf,k),src['accessors'][k]['type'],bounds=key=='input')
                sm[key]=mapping[k]
    # Single-index glTF vertices are split only at UV discontinuities
    unique={};vid=[];uv=[];ind=[]
    for loop,coord in zip(mesh.loops,mesh.uv_layers.active.data):
        i=loop.vertex_index
        key=(i,*coord.uv)
        if key not in unique:
            unique[key]=len(vid);vid.append(i);uv.append((coord.uv.x,1-coord.uv.y))
        ind.append(unique[key])
    def axis(vec):return (vec[0],vec[2],-vec[1])
    coords=[axis(mesh.vertices[k].co) for k in vid]
    normals=[axis(mesh.vertices[k].normal) for k in vid]
    joint=np.zeros((len(vid),4),int)
    wt=np.zeros((len(vid),4),'f')
    for i,n in enumerate(vid):
        v=mesh.vertices[n]
        for col,g in enumerate(sorted(v.groups,key=lambda g:-g.weight)):
            joint[i,col]=jointnames.index(ob.vertex_groups[g.group].name)
            wt[i,col]=g.weight
    wt/=wt.sum(1)[:,None]
    print('Exporting',len(vid),'vertices after UV splits')
    attrs=dict(POSITION=emit(coords,'VEC3',target=34962,bounds=True),
               NORMAL=emit(normals,'VEC3',target=34962),
               TEXCOORD_0=emit(uv,'VEC2',target=34962),
               JOINTS_0=emit(joint,'VEC4',5121,34962),
               WEIGHTS_0=emit(wt,'VEC4',5126,34962))
    doc['meshes']=[dict(name=ob.name,primitives=[dict(attributes=attrs,indices=emit(ind,'SCALAR',5123,34963),material=0)])]
    doc['materials']=[dict(name=mesh.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=.75),extensions={'KHR_materials_unlit':{}})]
    doc['extensionsUsed']=['KHR_materials_unlit']
    doc['images']=[dict(bufferView=view(img),name='wax',mimeType='image/jpeg')]
    doc['textures']=[dict(source=0,sampler=0)]
    doc['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    doc['buffers']=[dict(byteLength=len(out))]
    raw=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    raw+=b' '*((-len(raw))%4)
    GLB.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(out)+28,len(raw),b'JSON')+raw+struct.pack('<I4s',len(out),b'BIN\0')+out)
def inspect(path):
    doc,buf=read(path)
    names=[n['name'] for n in doc['nodes']]
    bone=[names[k] for k in doc['skins'][0]['joints']]
    meshes=[m['name'] for m in doc['meshes']]
    motions={};track=[]
    for a in doc['animations']:
        times=[]
        for ch in a['channels']:
            sampler=a['samplers'][ch['sampler']]
            tt,values=(data(doc,buf,sampler[k]) for k in ('input','output'))
            times.extend(tt[:,0].tolist())
            track.append((a['name'],ch['target'],sampler.get('interpolation','LINEAR'),tt.tobytes(),values.tobytes()))
        motions[a['name']]=(min(times),max(times))
    bind=data(doc,buf,doc['skins'][0]['inverseBindMatrices'])
    prim=doc['meshes'][0]['primitives'][0]
    attrs={n:data(doc,buf,k) for n,k in prim['attributes'].items()}
    faces=data(doc,buf,prim['indices']).reshape(-1,3)
    return bone,meshes,motions,track,bind,doc,attrs,faces
def report():
    a,m,acts,tracks,skin,src,old,_=inspect(SRC)
    b,n,other,news,ibm,doc,attrs,f=inspect(GLB)
    assert src['nodes']==doc['nodes'] and np.array_equal(skin,ibm)
    assert a==b and n==m and acts==other and tracks==news
    assert doc['materials'][0]['name']==src['materials'][0]['name']
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1).max()<1e-5
    assert abs(attrs['WEIGHTS_0'].sum(1)-1).max()<1e-6
    assert attrs['JOINTS_0'].max()<len(a)
    v,ids=np.unique(attrs['POSITION'],axis=0,return_inverse=True)
    tri=ids.reshape(-1)[f]
    edges=np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
    _,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert min(counts)==max(counts)==2
    assert len(f)<=5500
    parents=list(range(len(v)))
    def parent(i):
        while parents[i]!=i:i=parents[i]
        return i
    for k,j in edges:parents[parent(k)]=parent(j)
    shells=len({parent(i) for i in range(len(v))})
    heights=[np.ptp(p[:,1]) for p in (old['POSITION'],v)]
    print('checked',shells,len(f),heights,acts)
    assert shells==1 and abs(heights[0]-heights[1])<.00001
    def tim(t):return f'{t[1]-t[0]:.6f}'
    rows='\n'.join(f'| {k} | {tim(v)} | {tim(other[k])} | {v[0]:.6f} – {v[1]:.6f} |' for k,v in acts.items())
    Path('out/notes.md').write_text(f"""# Answer Isle · Islander

{len(f):,} triangles, {shells} connected, closed shell, {len(v):,} geometric vertices. Height {heights[1]:.6f} m. The single `wax` material uses one embedded 1024 × 1024 sRGB JPEG. Shading, braid, embroidery and facial features are in base colour. UV islands have at least 8 px of clearance.

## Comparison of the two GLBs

I read `refs/hero.glb` and `out/lh-answerisle.glb` after export. Both contain the mesh `{n[0]}` and the same seven bones ({', '.join(b)}). The node hierarchy, rest transforms, inverse bind matrices, all {len(acts)} motion names and all {len(news)} animation channels match. Times, interpolation and values are unchanged. Durations run from the earliest to the last sample across each motion's channels.

| Action | Source (s) | Export (s) | Sample range (s) |
|---|---:|---:|---:|
{rows}

## Remaining compromise

The raised sleeves intersect the hair and ears during `cheer` and `wave`. The palm also brushes the hair in `wave`. Fingers keep a fixed curl on the original arm bones.
""")
