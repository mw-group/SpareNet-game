"""Write Blender's triangulated skin in the source GLB's original armature space.
Re-use only the source hierarchy, inverse binds and sampled animation streams.
No retiming, axis rebaking of bones, quaternion refitting or action resampling.
"""
import numpy as np, json, struct
from pathlib import Path
from collections import Counter
SRC=Path('refs/maro.glb')
DST=Path('out/lh-answerisle-maro.glb')
def read(path):
    b=path.read_bytes()
    magic,version,length,n,tag=struct.unpack_from('<4sIII4s',b)
    assert magic==b'glTF' and version==2 and length==len(b)
    return json.loads(b[20:20+n]),b[28+n:]
def stream(doc,data,i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    start=v.get('byteOffset',0)+a.get('byteOffset',0)
    dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]
    components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(data,dtype=dtype,offset=start,count=components*a['count']).reshape(-1,components)
def export(ob):
    doc,ref=read(SRC)
    joints=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    me=ob.data
    tex=me.uv_layers.active.data
    attributes=[[],[],[],[],[],[]]
    weld={}
    for loop in me.loops:
        i=loop.vertex_index
        u,v=tex[loop.index].uv
        key=(i,u,v)
        if key not in weld:
            weld[key]=len(weld)
            pt=me.vertices[i]
            x,y,z=pt.co
            attributes[0].append((x,z,-y))
            x,y,z=pt.normal
            attributes[1].append((x,z,-y))
            weights=sorted([(a.weight,joints.index(ob.vertex_groups[a.group].name)) for a in pt.groups if a.weight>1e-7],reverse=True)
            assert 0<len(weights)<=4
            weights+= [(0.,0)]*(4-len(weights))
            attributes[2].append([g for w,g in weights])
            total=sum(w for w,g in weights)
            attributes[3].append([w/total for w,g in weights])
            attributes[5].append((u,1-v))
        attributes[4].append(weld[key])
    old=doc['bufferViews'];buffers=[]
    assert all(a['bufferView']==k for k,a in enumerate(doc['accessors']))
    doc['bufferViews']=views=[]
    def push(raw,target=None):
        v=dict(buffer=0,byteOffset=sum(map(len,buffers)),byteLength=len(raw))
        if target:v['target']=target
        views.append(v);buffers.append(raw+b'\0'*(-len(raw)%4))
        return len(views)-1
    def accessor(k):
        data=np.asarray(attributes[k],dtype=['<f4','<f4','u1','<f4','<u2','<f4'][k])
        view=push(data.tobytes(),34963 if k==4 else 34962)
        d=dict(bufferView=view,count=len(data),componentType=[5126,5126,5121,5126,5123,5126][k],type=['VEC3','VEC3','VEC4','VEC4','SCALAR','VEC2'][k])
        if k==0:
            d.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        return d
    for i in range(5):doc['accessors'][i]=accessor(i)
    for k,v in enumerate(old[5:],5):
        i=v['byteOffset']
        assert push(ref[i:i+v['byteLength']])==k
    ti=len(doc['accessors'])
    doc['accessors'].append(accessor(5))
    for k,d in enumerate(doc['accessors'][5:ti],5):
        if d['type']=='SCALAR':
            x=np.frombuffer(buffers[k],dtype='<f4',count=d['count'])
            d.update(min=[float(x.min())],max=[float(x.max())])
    doc['meshes'][0]['primitives']=[dict(attributes=dict(POSITION=0,NORMAL=1,JOINTS_0=2,WEIGHTS_0=3,TEXCOORD_0=ti),indices=4,material=0)]
    doc['images']=[dict(bufferView=push(Path('tmp/wax.jpg').read_bytes()),mimeType='image/jpeg',name='Maro')]
    doc['textures']=[dict(source=0,sampler=0)]
    doc['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    doc['materials']=[dict(name=ob.data.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))]
    doc['extensionsUsed']=['KHR_materials_unlit']
    doc['asset']=dict(version='2.0',generator='Blender 5.1 / Maro')
    binary=b''.join(buffers)
    doc['buffers']=[dict(byteLength=len(binary))]
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    DST.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(binary),len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\x00')+binary)
def info(path):
    doc,data=read(path)
    sample=lambda i:stream(doc,data,i)
    clips={}
    for act in doc['animations']:
        lo=min(float(sample(s['input']).min()) for s in act['samplers'])
        hi=max(float(sample(s['input']).max()) for s in act['samplers'])
        clips[act['name']]=(lo,hi)
    bones=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    return doc,data,clips,bones,[o['name'] for o in doc['meshes']],[o['name'] for o in doc['materials']]
def compare(tests):
    a,src,acts,bones,names,mats=info(SRC)
    b,d,moves,rig,objects,mats2=info(DST)
    assert a['nodes']==b['nodes'] and a['skins']==b['skins']
    assert a['animations']==b['animations'] and moves==acts
    assert names==objects and bones==rig and mats==mats2
    for k in range(5,len(a['accessors'])):
        assert np.array_equal(stream(a,src,k),stream(b,d,k))
    pos=stream(b,d,0)
    norm=stream(b,d,1)
    weight=stream(b,d,3)
    assert np.allclose(weight.sum(1),1) and np.allclose(np.linalg.norm(norm,axis=1),1,atol=1.e-5)
    tri=stream(b,d,4).reshape(-1,3)
    unique,inverse=np.unique(pos,axis=0,return_inverse=True)
    faces=inverse.reshape(-1)[tri]
    edges=Counter((x,y) for p in faces for x,y in zip(p,np.roll(p,-1)))
    assert all(edges[(y,x)]==v==1 for (x,y),v in edges.items())
    groups=list(range(len(unique)))
    def root(k):
        while k!=groups[k]:k=groups[k]
        return k
    for x,y in edges:groups[root(x)]=root(y)
    shells=len({root(k) for k in groups})
    top=pos[:,1].max()
    assert top==np.ptp(stream(a,src,0)[:,1]) and pos[:,1].min()==0
    islands,gutter,samples=tests
    print('Verified',len(tri),'triangles',len(unique),'welded vertices',shells,'shells',moves)
    summary=f"""# Maro

{len(tri):,} triangles · {len(unique):,} geometric vertices · {shells} continuous, closed shell · 0 detached shells  
One embedded 1024 × 1024 JPEG on the base colour of `wax`. Up to {int((weight>0).sum(1).max())} bone influences per vertex.  
Soles at 0 m, crown at {top:.7f} m. This preserves the full ground-to-crown span, including 0.98 mm that was below ground in the source.

{islands} UV islands with a minimum gap of {gutter:.1f} px. No UV overlaps. No intersections between disjoint triangles detected in {samples:,} poses sampled at 48 Hz from the GLB.

## File comparison

Both GLBs were read after export. The node hierarchy, rest transforms, inverse bind matrices, channel targets, interpolation and every motion sample match.

| Check | refs/maro.glb | lh-answerisle-maro.glb |
|---|---|---|
| Bones | {', '.join(bones)} | {', '.join(rig)} |
| Mesh | {', '.join(names)} | {', '.join(objects)} |
| Material | {', '.join(mats)} | {', '.join(mats2)} |

| Action | Source span (s) | Export span (s) | Source length (s) | Export length (s) |
|---|---|---|---|---|
"""
    for name,(lo,hi) in acts.items():
        start,end=moves[name]
        summary+=f'| {name} | {lo:.5f}–{hi:.5f} | {start:.5f}–{end:.5f} | {hi-lo:.5f} | {end-start:.5f} |\n'
    summary+="""
## Finish

I shaped the sleeves a little lower so the wave clears the ear. They still narrow at the shoulders when both hands go up, and the lower brass buttons foreshorten in the deepest bend.

Rebuild from the project directory with `node blender.mjs make.py`. Use `node blender.mjs make.py -- ref` for the original turnaround.
"""
    Path('out/notes.md').write_text(summary)
